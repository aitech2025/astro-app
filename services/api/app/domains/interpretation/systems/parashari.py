"""Parāśari: sidereal chart with whole-sign houses, read with rules from Brihat Jataka."""
from typing import Any

from app.domains.astronomy.ashtakavarga import effect
from app.domains.astronomy.birth_time import BirthWindow, birth_window
from app.domains.astronomy.chart import (
    NAKSHATRAS, SIGN_LORDS, SIGNS, Chart, charts_from, nakshatra_of, navamsa_of)
from app.domains.astronomy.ephemeris import PLANETS, sky_at
from app.domains.interpretation.evaluator import TopicResult, evaluate
from app.domains.interpretation.periods import coming_windows, current_period, period_lists
from app.domains.interpretation.rules import load_pack
from app.domains.interpretation.systems.base import (
    TIMING_YEARS_AHEAD, TOPICS, VIMSHOTTARI_YEAR_DAYS, Request, SystemReading, same, usable)

# Every choice that changes a result. Draft values, pending approval by a reviewer.
SETTINGS = {"zodiac": "sidereal", "ayanamsha": "lahiri", "houses": "whole_sign", "nodes": "mean",
            "vimshottari_year_days": VIMSHOTTARI_YEAR_DAYS}
_AREAS = (*TOPICS, "nature")


def read(request: Request) -> SystemReading:
    birth = request.birth
    window = birth_window(birth.birth_date, birth.local_birth_time, birth.iana_timezone,
                          birth.dst_fold, birth.margin_minutes)
    charts = charts_from(sky_at(window.samples, birth.latitude, birth.longitude))
    pack = load_pack("parashari-brihat-jataka")
    allowed = usable(pack, request)
    results = {a: evaluate(pack, charts, a, window.stated is not None) if allowed
               else TopicResult("abstained", "no_approved_rules", ()) for a in _AREAS}
    lists = period_lists(window, [c.longitude["Moon"] for c in charts], VIMSHOTTARI_YEAR_DAYS)
    return SystemReading(
        results, SETTINGS, pack, _chart(window, charts), current_period(lists, request.as_of),
        {t: _timing(results[t], lists, request) for t in TOPICS},
        _movements(charts, request) if allowed else [])


def _timing(result: TopicResult, lists, request: Request) -> list[dict[str, Any]]:
    """Sub-periods of the planets behind the themes (Brihat Jataka X.3)."""
    planets = {f.rule.timing_planet for f in result.findings if f.status == "applied"} - {None}
    return coming_windows(lists, request.as_of, TIMING_YEARS_AHEAD, lambda main, sub: sub in planets)


def _movements(charts: list[Chart], request: Request) -> list[dict[str, Any]]:
    """Where the planets are on the reading date, seen from the birth chart (Brihat Jataka IX)."""
    now = charts_from(sky_at((request.as_of,), request.birth.latitude, request.birth.longitude))[0]
    found = []
    for planet in PLANETS:
        agreed = same(effect(birth, now, planet) for birth in charts)
        points, direction, full = agreed or (None, None, None)
        found.append({"planet": planet, "sign": SIGNS[now.sign(planet)],
                      "house": same(_house(birth, now, planet) for birth in charts),
                      "points_of_8": points, "direction": direction, "full_effect": full})
    return found


def _house(birth: Chart, now: Chart, planet: str) -> int:
    return (now.sign(planet) - birth.sign("Lagna")) % 12 + 1


def _chart(window: BirthWindow, charts: list[Chart]) -> dict[str, Any]:
    exact = window.samples.index(window.stated) if window.stated else None
    planets = []
    for name in (*PLANETS, "Rahu", "Ketu"):
        sign = same(c.sign(name) for c in charts)
        star = same(nakshatra_of(c.longitude[name]) for c in charts)
        ninth = same(navamsa_of(c.longitude[name]) for c in charts)
        planets.append({
            "name": name,
            "longitude": None if exact is None else round(charts[exact].longitude[name], 4),
            "sign": None if sign is None else SIGNS[sign],
            "possible_signs": [SIGNS[s] for s in dict.fromkeys(c.sign(name) for c in charts)],
            "house": same(c.house(name, "Lagna") for c in charts),
            "nakshatra": None if star is None else NAKSHATRAS[star[0]],
            "pada": None if star is None else star[1],
            "navamsa_sign": None if ninth is None else SIGNS[ninth],
            "retrograde": same(c.speed[name] < 0 for c in charts),
            "combust": same(c.is_combust(name) for c in charts),
            "dignity": same(c.dignity(name) for c in charts) if name in PLANETS else None,
        })
    rising = same(c.sign("Lagna") for c in charts) if window.stated else None
    return {
        "rising_sign": None if rising is None else SIGNS[rising],
        "rising_sign_lord": None if rising is None else SIGN_LORDS[rising],
        "ascendant_longitude": None if exact is None else round(charts[exact].ascendant, 4),
        "planets": planets,
    }
