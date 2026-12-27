"""Vimśottarī periods from the Moon's position.

Period lengths come from the knowledge base reference table. The year length is a setting,
because traditions differ on it.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

ORDER = (("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10), ("Mars", 7),
         ("Rahu", 18), ("Jupiter", 16), ("Saturn", 19), ("Mercury", 17))
CYCLE_YEARS = 120
YEAR_DAYS = 365.25
_ARC = 360 / 27


@dataclass(frozen=True)
class SubPeriod:
    main: str
    sub: str
    start: datetime
    end: datetime


def sub_periods(moon_longitude: float, birth: datetime, year_days: float) -> list[SubPeriod]:
    """All sub-periods of the 120-year cycle running at birth. The first may begin before birth."""
    star, inside = divmod(moon_longitude, _ARC)
    first = int(star) % 9
    elapsed_years = inside / _ARC * ORDER[first][1]
    start = birth - timedelta(days=elapsed_years * year_days)
    periods, years = [], 0.0
    for m in range(9):
        main, main_years = ORDER[(first + m) % 9]
        for s in range(9):
            sub, sub_years = ORDER[(first + m + s) % 9]
            length = main_years * sub_years / CYCLE_YEARS
            periods.append(SubPeriod(main, sub, start + timedelta(days=years * year_days),
                                     start + timedelta(days=(years + length) * year_days)))
            years += length
    return periods


def running(periods: list[SubPeriod], at: datetime) -> SubPeriod | None:
    return next((p for p in periods if p.start <= at < p.end), None)
