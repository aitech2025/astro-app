"""Birth details in, the complete Vedic profile out. Deterministic: no clock, network, database or AI."""
import hashlib
import json
from collections.abc import Sequence
from datetime import datetime, timedelta
from types import SimpleNamespace
from typing import Any

from app.domains.astronomy import kp_cast
from app.domains.astronomy.birth import BirthInput, check_place
from app.domains.astronomy.birth_time import BirthWindow, birth_window, pinned_zone, timezone_data_version
from app.domains.astronomy.ephemeris import ephemeris_version
from app.domains.astronomy.kp import KpChart
from app.domains.astronomy.vimshottari import YEAR_DAYS
from app.domains.places.search import search_places
from app.domains.profile.dashas import ashtottari, chara, vimshottari, yogini
from app.domains.profile.extras import lal_kitab_periods
from app.domains.profile.facts import SANDHI_DEGREES, facts, sensitive_facts
from app.domains.profile.moment import Moment, moments
from app.domains.profile.moving import saturn_periods
from app.domains.profile.settle import settle
from app.domains.profile.vargas import VERSION as VARGA_VERSION
from app.domains.profile.yogas import RELEASE, describe

ENGINE_VERSION = "vedic-profile-0.3.0"
_PRECISION = 9
_TESTED_MINUTES = (1, 5, 15)
# A wider range never settles the finely divided charts, which change within minutes.
_KP_CANDIDATE_MARGIN = 60
_COMPATIBILITY = {"moon_sign": "moon_sign", "moon_sign_lord": "moon_sign_lord", "moon_sign_element": "moon_sign_element",
                  "nakshatra": "nakshatra", "nakshatra_pada": "nakshatra_pada", "gana": "nakshatra_gana",
                  "yoni": "nakshatra_yoni", "nadi": "nakshatra_nadi", "varna": "moon_sign_varna", "vashya": "moon_sign_vashya"}


def settings_used() -> dict[str, Any]:
    """Every choice that changes a result. Together with the versions, it makes a run repeatable."""
    return {
        "astrology_system": "Vedic (Parashari); Jaimini factors listed separately", "zodiac": "sidereal",
        "ayanamsha": "Lahiri", "house_system": "whole sign", "bhava_chalit": "Sripati",
        "node": "mean", "dasha_system": "Vimshottari", "dasha_year_days": YEAR_DAYS,
        "panchanga_convention": "position at the birth moment; the weekday changes at sunrise",
        "lunar_month_convention": "Amanta and Purnimanta both given",
        "year_convention": "Shaka and Chaitradi Vikrama; southern 60-year cycle",
        "sunrise_convention": "upper edge of the Sun, standard refraction, sea level",
        "ashtakavarga": "Brihat Jataka IX", "divisional_charts": VARGA_VERSION, "sandhi_degrees": SANDHI_DEGREES,
        "calculation_precision": f"64-bit throughout; stored to {_PRECISION} decimal places"}


def _digest(value: Any) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def input_hash(birth: BirthInput, place_label: str) -> str:
    return _digest([place_label, birth.birth_date.isoformat(), birth.local_birth_time and birth.local_birth_time.isoformat(),
                    birth.time_precision, birth.time_uncertainty_minutes, birth.dst_fold,
                    birth.latitude, birth.longitude, birth.iana_timezone])


def config_hash(allow_draft_rules: bool) -> str:
    """Changes whenever a stored profile would need recalculating, though the birth details have not changed."""
    return _digest([ENGINE_VERSION, ephemeris_version(), timezone_data_version(), settings_used(),
                    [RELEASE["id"], RELEASE["version"], allow_draft_rules]])


def build_profile(birth: BirthInput, place_label: str, allow_draft_rules: bool) -> dict[str, Any]:
    check_place(birth.latitude)
    zone = pinned_zone(birth.iana_timezone)

    window = birth_window(birth.birth_date, birth.local_birth_time, birth.iana_timezone, birth.dst_fold,
                          birth.margin_minutes)
    possible = _moments(window, birth)
    stated = None if window.stated is None else window.samples.index(window.stated)

    varies: dict[str, list] = {}
    found = settle([facts(m, zone, allow_draft_rules) for m in possible], stated, varies)
    ayanamsha = found.pop("ayanamsha")
    if ayanamsha is None:
        # It moves by about a ten-thousandth of an arcsecond an hour, so any moment of the day will do.
        ayanamsha = round(possible[0].ayanamsha, 5)
    for row in (*found["planets"], found["ascendant"]):
        row |= _degrees(row["longitude"])

    yogas = found.pop("yogas", None)
    traditional, lal_kitab = found.pop("traditional", None), found.pop("lal_kitab", None)
    close = {} if window.stated is None else _changes_near(birth, window.stated, zone)
    finely = None if window.stated is None else kp_cast.cast(birth)
    body = {
        "versions": {"engine": ENGINE_VERSION, "ephemeris": ephemeris_version(),
                     "timezone_data": timezone_data_version(), "knowledge_release": RELEASE},
        "settings": settings_used() | {"ayanamsha_degrees": ayanamsha},
        "birth": _birth(birth, place_label, window, zone),
        "reliability": {
            "birth_time": birth.time_precision, "uncertainty_minutes": birth.margin_minutes or None,
            "status": "incomplete" if window.stated is None else "successful",
            "warnings": _warnings(birth, possible, close),
            "depends_on_birth_time": {k: v for k, v in varies.items() if _headline(k)},
            "sections_affected": sorted({k.split(".")[0] for k in varies}),
            "changes_if_time_is_off_by": close},
        **found,
        "dashas": {"vimshottari": vimshottari(window, possible), "ashtottari": ashtottari(window, possible),
                   "chara": chara(window, possible), "yogini": yogini(window, possible)},
        "saturn_periods": saturn_periods(possible),
        "kp": _kp(finely),
        "candidates": _candidates(birth, window, possible, finely),
        "yogas": _drafts(yogas and describe(yogas)),
        "compatibility": {k: found["identity"][v] for k, v in _COMPATIBILITY.items()},
        "traditional": _drafts(traditional), "lal_kitab": _drafts(
            lal_kitab and {"houses": lal_kitab, "periods": lal_kitab_periods(birth.birth_date)}),
    }
    manglik = next((y for y in body["yogas"]["findings"] or [] if y["id"] == "manglik"), None)
    body["compatibility"]["manglik"] = manglik and manglik["status"]
    body = _rounded(body)
    return {**body, "input_hash": input_hash(birth, place_label), "config_hash": config_hash(allow_draft_rules),
            "output_hash": _digest(body)}


def without_drafts(result: dict[str, Any]) -> dict[str, Any]:
    """A profile saved while draft rules were on, as it may be shown once they are off."""
    return result | {"yogas": _drafts(None), "traditional": _drafts(None),
                     "lal_kitab": _drafts(None),
                     "compatibility": result["compatibility"] | {"manglik": None}}


def for_consumer(result: dict[str, Any]) -> dict[str, Any]:
    """The profile without the workings of Astro's prediction methods, which are not shown to users."""
    shown = {k: v for k, v in result.items() if k not in ("kp", "candidates")}
    findings = result["yogas"]["findings"]
    return shown | {
        "settings": {k: v for k, v in result["settings"].items() if k not in ("divisional_charts", "ashtakavarga")} | {"astrology_system": "Vedic"},
        "yogas": result["yogas"] | {"findings": findings and [
            {k: v for k, v in f.items() if k not in ("source", "source_checked")} for f in findings]}}


def _kp(cast: tuple[BirthWindow, list[KpChart]] | None) -> dict[str, Any]:
    """KP's own cusps, lords and periods, with KP's ayanamsha. Never mixed into the sections above."""
    if cast is None:
        return {"available": False, "reason": "birth_time_needed"}
    window, charts = cast
    placed = [SimpleNamespace(instant=at, chart=chart) for at, chart in zip(window.samples, charts)]
    return {"available": True, "settings": kp_cast.SETTINGS, **kp_cast.chart_details(window, charts),
            "vimshottari": vimshottari(window, placed)}


def _candidates(birth: BirthInput, window: BirthWindow, possible: Sequence[Moment],
                finely: tuple[BirthWindow, list[KpChart]] | None) -> dict[str, Any]:
    """The positions at every possible birth moment, for the prediction engine.

    The sections above keep only what every moment agrees on. A rule can still hold at every moment
    when its parts do not, so predictions need the moments themselves.
    """
    kp_moments = None
    if finely is not None and birth.margin_minutes <= _KP_CANDIDATE_MARGIN:
        kp_moments = [{"at": at.isoformat(), "longitude": c.longitude, "speed": c.speed, "cusps": c.cusps}
                      for at, c in zip(finely[0].samples, finely[1])]
    return {"stated": window.stated and window.stated.isoformat(),
            "moments": [{"at": m.instant.isoformat(), "longitude": m.chart.longitude, "speed": m.chart.speed,
                         "ascendant": m.chart.ascendant} for m in possible],
            "kp_moments": kp_moments}


def _moments(window: BirthWindow, birth: BirthInput) -> list[Moment]:
    return moments(window, birth.latitude, birth.longitude, birth.iana_timezone)


def _rounded(value: Any) -> Any:
    """Applied once, after every calculation, so the same input gives the same hash on any machine."""
    if isinstance(value, float):
        return round(value, _PRECISION) + 0.0
    if isinstance(value, dict):
        return {k: _rounded(v) for k, v in value.items()}
    return [_rounded(v) for v in value] if isinstance(value, (list, tuple)) else value


def _degrees(longitude: float | None) -> dict[str, int | None]:
    """Cut, not rounded, so a planet at the end of a sign is never shown in the next."""
    if longitude is None:
        return {"degree": None, "minute": None, "second": None}
    seconds = int(longitude % 30 * 3600)
    return {"degree": seconds // 3600, "minute": seconds // 60 % 60, "second": seconds % 60}


def _drafts(findings: Any) -> dict[str, Any]:
    if findings is None:
        return {"status": "awaiting_approval", "findings": None}
    return {"status": "draft", "findings": findings}


def _birth(birth: BirthInput, label: str, window: BirthWindow, zone) -> dict[str, Any]:
    place = next((p for p in search_places(label, limit=5)
                  if abs(p.latitude - birth.latitude) < 0.01 and abs(p.longitude - birth.longitude) < 0.01), None)
    local = window.stated and window.stated.astimezone(zone)
    return {
        "date": birth.birth_date.isoformat(),
        "time": birth.local_birth_time and birth.local_birth_time.isoformat(),
        "utc": window.stated and window.stated.isoformat(),
        "utc_offset_minutes": local and local.utcoffset() / timedelta(minutes=1),
        "daylight_saving": local and bool(local.dst()),
        "timezone": birth.iana_timezone, "latitude": birth.latitude, "longitude": birth.longitude,
        "place": {"label": label, "city": place and place.name, "state": place and place.region,
                  "country": place and place.country, "verified": place is not None,
                  "timezone_verified": place is not None and place.iana_timezone == birth.iana_timezone}}


def _headline(path: str) -> bool:
    return path.split(".")[0] in ("identity", "panchanga", "planets", "ascendant") and "aspected" not in path


def _changes_near(birth: BirthInput, stated: datetime, zone) -> dict[str, list[str]]:
    """Headline facts that would differ if the stated time were wrong by a few minutes either way."""
    instants = {stated + timedelta(minutes=side * n) for n in (0, *_TESTED_MINUTES) for side in (-1, 1)}
    checked = {m.instant: sensitive_facts(m, zone)
               for m in _moments(BirthWindow(stated, tuple(sorted(instants))), birth)}
    base = checked[stated]
    return {str(n): [k for k, v in base.items()
                     if any(checked[stated + timedelta(minutes=side * n)][k] != v for side in (-1, 1))]
            for n in _TESTED_MINUTES}


def _warnings(birth: BirthInput, possible: Sequence[Moment],
              close: dict[str, list[str]]) -> list[dict[str, str]]:
    notes = []

    def warn(code: str, text: str) -> None:
        notes.append({"code": code, "text": text})

    if birth.local_birth_time is None:
        warn("birth_time_unknown", "No birth time was given. Anything that depends on it is left empty.")
    elif birth.margin_minutes:
        warn("birth_time_uncertain", f"Checked {birth.margin_minutes} minutes either side of the time given. "
             "Anything that changes in that range is left empty, and exact degrees and dates are for the time given.")
    if any("ascendant_sign" in name for name in close.get("5", ())):
        warn("ascendant_near_boundary", "The rising sign would change if the birth time were wrong by five minutes.")
    if any(name == "identity.nakshatra" for name in close.get("15", ())):
        warn("nakshatra_near_boundary", "The birth star would change if the birth time were wrong by 15 minutes.")
    if birth.birth_date.year < 1970:
        warn("old_timezone", "Timezone records before 1970 can be incomplete. Check the local time used at birth.")
    if any(m.day is None for m in possible):
        warn("no_sunrise", "The Sun did not rise or set here on this date, so the weekday and sunrise are left empty.")
    return notes
