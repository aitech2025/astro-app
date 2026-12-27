"""Birth details in, chart and prediction out. Deterministic: no clock, network or database."""
import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import date, datetime, time, timedelta
from typing import Any

from app.domains.astronomy import vimshottari
from app.domains.astronomy.birth_time import BirthWindow, birth_window, timezone_data_version
from app.domains.astronomy.chart import NAKSHATRAS, SIGN_LORDS, SIGNS, Chart, charts_from, nakshatra_of, navamsa_of
from app.domains.astronomy.ephemeris import PLANETS, ephemeris_version, sky_at
from app.domains.interpretation.consolidation import POLICY_VERSION, consolidate
from app.domains.interpretation.evaluator import Finding, TopicResult, evaluate
from app.domains.interpretation.rules import RulePack, load_pack

ENGINE_VERSION = "0.1.0"
TOPICS = ("career", "money")
MAX_LATITUDE = 66.0


class UnsupportedPlace(ValueError):
    pass


@dataclass(frozen=True)
class CalculationSettings:
    """Every choice that changes a result. Draft values, pending approval by a reviewer."""

    zodiac: str = "sidereal"
    ayanamsha: str = "lahiri"
    houses: str = "whole_sign"
    nodes: str = "mean"
    vimshottari_year_days: float = 365.25
    rounded_time_margin_minutes: int = 15
    timing_years_ahead: int = 5


SETTINGS = CalculationSettings()


@dataclass(frozen=True)
class BirthInput:
    birth_date: date
    local_birth_time: time | None
    time_precision: str
    time_uncertainty_minutes: int | None
    dst_fold: int | None
    latitude: float
    longitude: float
    iana_timezone: str


def predict(birth: BirthInput, as_of: datetime, allow_draft_rules: bool,
            pack: RulePack | None = None) -> dict[str, Any]:
    if abs(birth.latitude) > MAX_LATITUDE:
        raise UnsupportedPlace("Birthplaces inside the polar circles are not supported yet.")
    pack = pack or load_pack("parashari-brihat-jataka")
    margin = {"rounded": SETTINGS.rounded_time_margin_minutes,
              "approximate": birth.time_uncertainty_minutes or 0}.get(birth.time_precision, 0)
    window = birth_window(birth.birth_date, birth.local_birth_time, birth.iana_timezone,
                          birth.dst_fold, margin)
    charts = charts_from(sky_at(window.samples, birth.latitude, birth.longitude))
    known = window.stated is not None
    usable = pack.status == "approved" or allow_draft_rules

    results = {t: evaluate(pack, charts, t, known) if usable
               else TopicResult("abstained", "no_approved_rules", ()) for t in (*TOPICS, "nature")}
    periods = _periods(window, charts)
    body = {
        "settings": asdict(SETTINGS),
        "versions": {
            "engine": ENGINE_VERSION, "ephemeris": ephemeris_version(),
            "timezone_data": timezone_data_version(), "consolidation_policy": POLICY_VERSION,
            "rule_pack": f"{pack.pack_id} {pack.version}", "rule_pack_status": pack.status},
        "birth_time_known": known,
        "utc_instant": window.stated.isoformat() if known else None,
        "chart": _chart(window, charts),
        "current_period": _current(periods, as_of),
        "themes": _themes(results["nature"]),
        "predictions": [_prediction(t, results[t], periods, as_of) for t in TOPICS],
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {**body, "result_hash": hashlib.sha256(canonical.encode()).hexdigest()}


def _same(values) -> Any | None:
    """The value, if every possible chart agrees on it."""
    found = set(values)
    return found.pop() if len(found) == 1 else None


def _chart(window: BirthWindow, charts: list[Chart]) -> dict[str, Any]:
    exact = window.samples.index(window.stated) if window.stated else None
    planets = []
    for name in (*PLANETS, "Rahu", "Ketu"):
        sign = _same(c.sign(name) for c in charts)
        star = _same(nakshatra_of(c.longitude[name]) for c in charts)
        ninth = _same(navamsa_of(c.longitude[name]) for c in charts)
        planets.append({
            "name": name,
            "longitude": None if exact is None else round(charts[exact].longitude[name], 4),
            "sign": None if sign is None else SIGNS[sign],
            "possible_signs": [SIGNS[s] for s in dict.fromkeys(c.sign(name) for c in charts)],
            "house": _same(c.house(name, "Lagna") for c in charts),
            "nakshatra": None if star is None else NAKSHATRAS[star[0]],
            "pada": None if star is None else star[1],
            "navamsa_sign": None if ninth is None else SIGNS[ninth],
            "retrograde": _same(c.speed[name] < 0 for c in charts),
            "combust": _same(c.is_combust(name) for c in charts),
            "dignity": _same(c.dignity(name) for c in charts) if name in PLANETS else None,
        })
    rising = _same(c.sign("Lagna") for c in charts) if window.stated else None
    return {
        "rising_sign": None if rising is None else SIGNS[rising],
        "rising_sign_lord": None if rising is None else SIGN_LORDS[rising],
        "ascendant_longitude": None if exact is None else round(charts[exact].ascendant, 4),
        "planets": planets,
    }


def _periods(window: BirthWindow, charts: list[Chart]) -> list[list[vimshottari.SubPeriod]]:
    """Period lists for the edges and the stated time. The edges bound every date between them."""
    picks = {0, len(charts) - 1}
    if window.stated:
        picks.add(window.samples.index(window.stated))
    return [vimshottari.sub_periods(charts[i].longitude["Moon"], window.samples[i],
                                    SETTINGS.vimshottari_year_days) for i in sorted(picks)]


def _dates(options: list[vimshottari.SubPeriod]) -> dict[str, Any]:
    """The middle estimate, with how far the date could move because of the birth time."""
    middle = options[len(options) // 2]
    spread = max(abs(o.start - middle.start) for o in options)
    return {"main_planet": middle.main, "sub_planet": middle.sub,
            "start": middle.start.date().isoformat(), "end": middle.end.date().isoformat(),
            "date_uncertainty_days": round(spread / timedelta(days=1))}


def _current(periods: list[list[vimshottari.SubPeriod]], as_of: datetime) -> dict[str, Any] | None:
    now = [vimshottari.running(p, as_of) for p in periods]
    if None in now or len({(p.main, p.sub) for p in now}) > 1:
        return None
    return _dates(now)


def _timing(result: TopicResult, periods, as_of: datetime) -> list[dict[str, Any]]:
    """Sub-periods of the planets behind the career and income themes (Brihat Jataka X.3)."""
    if _current(periods, as_of) is None:
        return []
    planets = {f.rule.timing_planet for f in result.findings if f.status == "applied"} - {None}
    horizon = as_of + timedelta(days=SETTINGS.timing_years_ahead * 365.25)
    windows = []
    for options in zip(*periods):
        middle = options[len(options) // 2]
        if len({(o.main, o.sub) for o in options}) == 1 and middle.sub in planets \
                and middle.end > as_of and middle.start < horizon:
            windows.append(_dates(list(options)))
    return windows


def _finding(f: Finding) -> dict[str, Any]:
    return {"rule_id": f.rule.rule_id, "text": f.rule.text, "direction": f.rule.direction,
            "status": f.status, "strength": f.strength, "planet": f.rule.scaled_by,
            "source": {"locator": f.rule.source.locator, "quote": f.rule.source.quote}}


def _themes(result: TopicResult) -> list[dict[str, Any]]:
    return [_finding(f) for f in result.findings if f.status == "applied"]


def _prediction(topic: str, result: TopicResult, periods, as_of: datetime) -> dict[str, Any]:
    combined = consolidate({"parashari": result.conclusion, "kp": "abstained", "prashna": "abstained"})
    return {
        "topic": topic,
        "outcome": combined.outcome,
        "agreement_label": combined.label,
        "systems_answered": combined.answered,
        "systems": [
            {"system": "parashari", "conclusion": result.conclusion,
             "abstention_reason": result.abstention_reason,
             "findings": [_finding(f) for f in result.findings]},
            {"system": "kp", "conclusion": "abstained",
             "abstention_reason": "no_approved_rules", "findings": []},
            {"system": "prashna", "conclusion": "abstained",
             "abstention_reason": "no_question", "findings": []},
        ],
        "timing": _timing(result, periods, as_of),
    }
