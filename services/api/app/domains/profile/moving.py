"""What depends on a later date: Saturn over the Moon, the yearly chart and today's positions."""
from collections.abc import Sequence
from datetime import date, datetime, timedelta
from typing import Any

from app.domains.astronomy.birth_time import BirthWindow
from app.domains.astronomy.chart import NAKSHATRAS, SIGNS, Chart, charts_from, house_from, nakshatra_of, sign_of
from app.domains.astronomy.ephemeris import SUPPORTED_YEARS, saturn_signs, sky_at, sun_reaches
from app.domains.astronomy.vimshottari import CYCLE_YEARS, ORDER
from app.domains.profile.moment import Moment, moments
from app.domains.profile.settle import same

# Houses from the Moon sign.
_SATURN_PHASES = {12: ("Sade Sati", "Rising"), 1: ("Sade Sati", "Peak"), 2: ("Sade Sati", "Setting"),
                  4: ("Small Panoti", None), 8: ("Small Panoti", None)}


class NeedsBirthTime(ValueError):
    pass


def saturn_periods(possible: Sequence[Moment]) -> dict[str, Any]:
    """Sade Sati and Small Panoti from birth to the last supported year. Needs only the Moon sign."""
    moon = same(m.chart.sign("Moon") for m in possible)
    until = f"{SUPPORTED_YEARS[1]}-12-31"
    if moon is None:
        return {"available": False, "reason": "birth_time_needed", "until": until, "periods": None}
    entries = saturn_signs()
    ends = [start for start, _ in entries[1:]] + [None]
    periods = []
    for (start, sign), end in zip(entries, ends):
        kind, phase = _SATURN_PHASES.get(house_from(moon, sign), (None, None))
        if kind and (end is None or end > possible[0].instant):
            # An end of None is past the last supported year.
            periods.append({"kind": kind, "phase": phase, "saturn_sign": SIGNS[sign],
                            "start": start.date().isoformat(), "end": end and end.date().isoformat()})
    return {"available": True, "until": until, "periods": periods}


def _placed(name: str, longitude: float, speed: float, rising: int | None) -> dict[str, Any]:
    star, pada = nakshatra_of(longitude)
    sign = sign_of(longitude)
    return {"name": name, "sign": SIGNS[sign], "longitude": round(longitude, 6), "degree": round(longitude % 30, 6),
            "nakshatra": NAKSHATRAS[star], "nakshatra_pada": pada, "retrograde": speed < 0,
            "house": None if rising is None else house_from(rising, sign)}


def planets_on(at: datetime) -> Chart:
    """Where the planets are at a moment. Its ascendant means nothing, because no place is given."""
    return charts_from(sky_at((at,), 0.0, 0.0))[0]


def transits(profile: dict[str, Any], at: datetime) -> dict[str, Any]:
    """Where the planets are at a moment, seen from the birth chart. Background only: it draws no conclusion."""
    sky = sky_at((at,), 0.0, 0.0)
    rising, moon = (None if name is None else SIGNS.index(name) for name in
                    (profile["ascendant"]["sign"], profile["identity"]["moon_sign"]))
    points = profile["ashtakavarga"]["bhinnashtakavarga"]
    rows = []
    for name, x in sky.longitude.items():
        row = _placed(name, float(x[0]), float(sky.speed[name][0]), rising)
        sign = SIGNS.index(row["sign"])
        given = points.get(name)
        rows.append(row | {"house_from_moon": None if moon is None else house_from(moon, sign),
                           "points_of_8": None if given is None else given[sign]})
    return {"at": at.isoformat(timespec="minutes"), "planets": rows}


def year_chart(profile: dict[str, Any], year: int) -> dict[str, Any]:
    """Varshaphal: the sky when the Sun returns to its birth longitude, cast for the birthplace."""
    birth = profile["birth"]
    if birth["utc"] is None or profile["reliability"]["uncertainty_minutes"]:
        raise NeedsBirthTime("The yearly chart needs an exact time of birth.")
    born = datetime.fromisoformat(birth["utc"])
    age = year - date.fromisoformat(birth["date"]).year
    if age < 0 or year >= SUPPORTED_YEARS[1]:
        raise ValueError(f"Choose a year from the year of birth to {SUPPORTED_YEARS[1] - 1}.")
    sun = next(p["longitude"] for p in profile["planets"] if p["name"] == "Sun")

    def returns(count: int) -> datetime:
        return born if count == 0 else sun_reaches(sun, born + timedelta(days=count * 365.256363))

    start, end = returns(age), returns(age + 1)
    m = moments(BirthWindow(start, (start,)), birth["latitude"], birth["longitude"], birth["timezone"])[0]
    rising = m.chart.sign("Lagna")
    muntha = (SIGNS.index(profile["ascendant"]["sign"]) + age) % 12
    star = NAKSHATRAS.index(profile["identity"]["nakshatra"])
    lord = (star + age) % 9
    periods, passed = [], 0.0
    for name, years in ORDER[lord:] + ORDER[:lord]:
        begins = start + (end - start) * passed
        passed += years / CYCLE_YEARS
        periods.append({"planet": name, "start": begins.date().isoformat(),
                        "end": (start + (end - start) * passed).date().isoformat()})
    return {"year": year, "completed_age": age, "start": start.isoformat(timespec="seconds"),
            "end": end.isoformat(timespec="seconds"),
            "ascendant": {"sign": SIGNS[rising], "degree": round(m.chart.ascendant % 30, 6)},
            "planets": [_placed(p, x, m.chart.speed[p], rising) for p, x in m.chart.longitude.items()],
            "muntha": {"sign": SIGNS[muntha], "house": house_from(rising, muntha)},
            "mudda_dasha": periods}

