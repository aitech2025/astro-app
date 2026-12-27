"""KP: Placidus cusps, sub lords and significators. Needs a birth time, so it abstains without one."""
from typing import Any

from app.domains.astronomy.kp import KpChart
from app.domains.astronomy.kp_cast import SETTINGS, chart_details
from app.domains.astronomy.vimshottari import YEAR_DAYS
from app.domains.interpretation.evaluator import TopicResult, evaluate
from app.domains.interpretation.periods import coming_windows, current_period, period_lists
from app.domains.interpretation.rules import RulePack, load_pack
from app.domains.interpretation.systems.base import (
    TIMING_YEARS_AHEAD, TOPICS, Request, SystemReading, abstain, usable)


def read(request: Request) -> SystemReading:
    pack = load_pack("kp-astrology-for-beginners")
    if request.birth.window.stated is None:
        return SystemReading(abstain("birth_time_needed"), SETTINGS, pack)
    if request.finely is None:
        return SystemReading(abstain("birth_time_too_uncertain"), SETTINGS, pack)
    window, charts = request.finely.window, list(request.finely.charts)
    results = {t: evaluate(pack, charts, t, True) for t in TOPICS} if usable(pack, request) \
        else abstain("no_approved_rules")
    lists = period_lists(window, [c.longitude["Moon"] for c in charts], YEAR_DAYS)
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
