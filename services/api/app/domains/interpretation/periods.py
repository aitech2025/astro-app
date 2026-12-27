"""Vimśottarī period windows for a reading, allowing for an uncertain birth time."""
from collections.abc import Callable, Sequence
from datetime import datetime, timedelta
from typing import Any

from app.domains.astronomy.birth_time import BirthWindow
from app.domains.astronomy.vimshottari import SubPeriod, running, sub_periods

PeriodLists = list[list[SubPeriod]]


def period_lists(window: BirthWindow, moon: Sequence[float], year_days: float) -> PeriodLists:
    """Period lists for the edges and the stated time. The edges bound every date between them."""
    picks = {0, len(moon) - 1}
    if window.stated:
        picks.add(window.samples.index(window.stated))
    return [sub_periods(moon[i], window.samples[i], year_days) for i in sorted(picks)]


def _dates(options: list[SubPeriod]) -> dict[str, Any]:
    """The middle estimate, with how far the date could move because of the birth time."""
    middle = options[len(options) // 2]
    spread = max(abs(o.start - middle.start) for o in options)
    return {"main_planet": middle.main, "sub_planet": middle.sub,
            "start": middle.start.date().isoformat(), "end": middle.end.date().isoformat(),
            "date_uncertainty_days": round(spread / timedelta(days=1))}


def current_period(lists: PeriodLists, as_of: datetime) -> dict[str, Any] | None:
    now = [running(p, as_of) for p in lists]
    if None in now or len({(p.main, p.sub) for p in now}) > 1:
        return None
    return _dates(now)


def coming_windows(lists: PeriodLists, as_of: datetime, years_ahead: int,
                   matters: Callable[[str, str], bool]) -> list[dict[str, Any]]:
    """Present and coming sub-periods whose main and sub planet matter to the topic."""
    if current_period(lists, as_of) is None:
        return []
    horizon = as_of + timedelta(days=years_ahead * 365.25)
    windows = []
    for options in zip(*lists):
        middle = options[len(options) // 2]
        if len({(o.main, o.sub) for o in options}) == 1 and matters(middle.main, middle.sub) \
                and middle.end > as_of and middle.start < horizon:
            windows.append(_dates(list(options)))
    return windows
