"""KP: Placidus cusps, sub lords and significators. Needs a birth time, so it abstains without one."""
from dataclasses import asdict
from datetime import timedelta
from typing import Any

from app.domains.astronomy.birth_time import BirthWindow, birth_window
from app.domains.astronomy.ephemeris import geocentric_latitude, krishnamurti_ayanamsha, sky_at
from app.domains.astronomy.kp import KpChart, kp_charts_from
from app.domains.interpretation.evaluator import TopicResult, evaluate
from app.domains.interpretation.periods import coming_windows, current_period, period_lists
from app.domains.interpretation.rules import RulePack, load_pack
from app.domains.interpretation.systems.base import (
    TIMING_YEARS_AHEAD, TOPICS, VIMSHOTTARI_YEAR_DAYS, BirthInput, Request, SystemReading, abstain, same, usable)

# Every choice that changes a result. Draft values, pending approval by a reviewer.
SETTINGS = {"zodiac": "sidereal", "ayanamsha": "krishnamurti", "houses": "placidus",
            "cusp_latitude": "geocentric", "nodes": "mean",
            "vimshottari_year_days": VIMSHOTTARI_YEAR_DAYS}
# The sub lord of a cusp can change within three minutes, so test an uncertain time every minute.
_STEP = timedelta(minutes=1)


def cast(birth: BirthInput) -> tuple[BirthWindow, list[KpChart]]:
    """KP charts across the possible birth moments. Needs a birth time."""
    window = birth_window(birth.birth_date, birth.local_birth_time, birth.iana_timezone,
                          birth.dst_fold, birth.margin_minutes, _STEP)
    return window, kp_charts_from(sky_at(window.samples, geocentric_latitude(birth.latitude),
                                         birth.longitude, krishnamurti_ayanamsha))


def read(request: Request) -> SystemReading:
    birth = request.birth
    pack = load_pack("kp-astrology-for-beginners")
    if birth.local_birth_time is None:
        return SystemReading(abstain("birth_time_needed"), SETTINGS, pack)
    window, charts = cast(birth)
    results = {t: evaluate(pack, charts, t, True) for t in TOPICS} if usable(pack, request) \
        else abstain("no_approved_rules")
    lists = period_lists(window, [c.longitude["Moon"] for c in charts], VIMSHOTTARI_YEAR_DAYS)
    return SystemReading(results, SETTINGS, pack, chart_details(window, charts),
                         current_period(lists, request.as_of), _timing(pack, results, charts, lists, request))


def _timing(pack: RulePack, results: dict[str, TopicResult], charts: list[KpChart], lists,
            request: Request) -> dict[str, list[dict[str, Any]]]:
    """Periods whose two planets both signify the topic's houses. None if the matter is not promised."""
    found = {}
    for rule in pack.periods:
        if results[rule.topic].conclusion not in ("supportive", "mixed"):
            found[rule.topic] = []
            continue
        houses = set(rule.houses)
        able = {p for p in charts[0].longitude
                if all(c.star_level[p] & houses and c.sub_level[p] & houses for c in charts)}
        found[rule.topic] = coming_windows(lists, request.as_of, TIMING_YEARS_AHEAD,
                                           lambda main, sub: {main, sub} <= able)
    return found


def chart_details(window: BirthWindow, charts: list[KpChart]) -> dict[str, Any]:
    exact = charts[window.samples.index(window.stated)]

    def lords(pick) -> dict[str, str | None]:
        options = [asdict(pick(c)) for c in charts]
        return {f"{k}_lord": same(o[k] for o in options) for k in options[0]}

    def houses(pick) -> list[int] | None:
        agreed = same(pick(c) for c in charts)
        return None if agreed is None else sorted(agreed)

    return {
        "cusps": [{"house": h, "longitude": round(exact.cusps[h - 1], 4),
                   **lords(lambda c: c.cusp_lords[h])} for h in range(1, 13)],
        "planets": [{"name": p, "longitude": round(exact.longitude[p], 4),
                     "house": same(c.occupied[p] for c in charts),
                     **lords(lambda c: c.planet_lords[p]),
                     "signifies_by_star": houses(lambda c: c.star_level[p]),
                     "signifies_by_sub": houses(lambda c: c.sub_level[p])} for p in exact.longitude],
    }
