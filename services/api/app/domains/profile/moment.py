"""One possible birth moment: the sky, and the Hindu day it falls in."""
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from functools import cached_property

import numpy as np

from app.domains.astronomy.birth_time import BirthWindow, pinned_zone
from app.domains.astronomy.chart import ENEMIES, FRIENDS, SIGN_LORDS, Chart, charts_from, house_from
from app.domains.astronomy.ephemeris import new_moon, outer_planets_at, sky_at, sunrise_sunset
from app.domains.profile.tables import ASPECTS

SYNODIC_MONTH = 29.530589


@dataclass(frozen=True)
class SunDay:
    """A Hindu day runs from one sunrise to the next."""

    date: date
    sunrise: datetime
    sunset: datetime
    next_sunrise: datetime
    sun_at_sunrise: float


@dataclass(frozen=True)
class LunarMonth:
    """From one new moon to the next, with the Sun's sidereal longitude at each."""

    start: datetime
    end: datetime
    sun_at_start: float
    sun_at_end: float


@dataclass(frozen=True)
class Moment:
    instant: datetime
    chart: Chart
    latitude: dict[str, float]
    midheaven: float
    ayanamsha: float
    obliquity: float
    # None near the polar circles, on dates when the Sun does not rise or set.
    day: SunDay | None
    month: LunarMonth
    # Longitude and daily speed of Uranus, Neptune and Pluto.
    outer: dict[str, tuple[float, float]] = field(default_factory=dict)

    def house(self, planet: str) -> int:
        return self.chart.house(planet, "Lagna")

    def lord(self, house: int) -> str:
        return self.chart.lord_of_house(house, "Lagna")

    def together(self, one: str, other: str) -> bool:
        return self.chart.sign(one) == self.chart.sign(other)

    def aspects_sign(self, planet: str, sign: int) -> bool:
        return house_from(self.chart.sign(planet), sign) in ASPECTS.get(planet, (7,))

    def aspects(self, planet: str, other: str) -> bool:
        return planet != other and self.aspects_sign(planet, self.chart.sign(other))

    def relation(self, planet: str, other: str) -> str:
        """Natural and temporary friendship combined (Parashara 3.55-58)."""
        score = (other in FRIENDS[planet]) - (other in ENEMIES[planet])
        near = house_from(self.chart.sign(planet), self.chart.sign(other)) in (2, 3, 4, 10, 11, 12)
        return {2: "great_friend", 1: "friend", 0: "neutral", -1: "enemy", -2: "great_enemy"}[
            score + (1 if near else -1)]

    def relation_to_sign(self, planet: str, sign: int) -> str:
        lord = SIGN_LORDS[sign]
        return "own" if lord == planet else self.relation(planet, lord)

    @cached_property
    def born_by_day(self) -> bool | None:
        return None if self.day is None else self.instant < self.day.sunset

    @cached_property
    def elongation(self) -> float:
        return (self.chart.longitude["Moon"] - self.chart.longitude["Sun"]) % 360


def _sun_days(first: datetime, last: datetime, latitude: float, longitude: float, zone_name: str) -> list[SunDay]:
    zone = pinned_zone(zone_name)
    start = first.astimezone(zone).date() - timedelta(days=1)
    count = (last.astimezone(zone).date() - start).days + 2
    dates = [start + timedelta(days=n) for n in range(count)]
    # Bounded by local mean midnight, so odd legal time zones cannot split a day's light.
    # Some islands keep the date from across the date line, so the offset is matched to their clock.
    legal, solar = first.astimezone(zone).utcoffset() / timedelta(hours=1), longitude / 15
    solar += 24 * round((legal - solar) / 24)
    midnight = [datetime(d.year, d.month, d.day, tzinfo=timezone.utc) - timedelta(hours=solar)
                for d in dates]
    found = [sunrise_sunset(m, m + timedelta(days=1), latitude, longitude) for m in midnight]
    pairs = [(d, rise, sunset, following[0]) for d, (rise, sunset), following in zip(dates, found, found[1:])
             if rise and sunset and following[0] and rise < sunset]
    if not pairs:
        return []
    suns = sky_at(tuple(p[1] for p in pairs), latitude, longitude).longitude["Sun"]
    return [SunDay(*pair, float(sun)) for pair, sun in zip(pairs, suns)]


def _lunar_months(first: datetime, elongation: float, last: datetime) -> list[LunarMonth]:
    moons = [new_moon(first - timedelta(days=elongation / 360 * SYNODIC_MONTH))]
    if moons[0][0] > first:
        moons.insert(0, new_moon(moons[0][0] - timedelta(days=SYNODIC_MONTH)))
    while moons[-1][0] <= last:
        moons.append(new_moon(moons[-1][0] + timedelta(days=SYNODIC_MONTH)))
    return [LunarMonth(a[0], b[0], a[1], b[1]) for a, b in zip(moons, moons[1:])]


def moments(window: BirthWindow, latitude: float, longitude: float, zone_name: str) -> list[Moment]:
    sky = sky_at(window.samples, latitude, longitude)
    charts, outer = charts_from(sky), outer_planets_at(window.samples)
    first, last = window.samples[0], window.samples[-1]
    days = _sun_days(first, last, latitude, longitude, zone_name)
    months = _lunar_months(first, (charts[0].longitude["Moon"] - charts[0].longitude["Sun"]) % 360, last)
    return [Moment(
        instant, chart, {k: float(v[i]) for k, v in sky.latitude.items()}, float(sky.cusps[9, i]),
        float(sky.ayanamsha[i]), float(np.atleast_1d(sky.obliquity)[i]),
        next((d for d in days if d.sunrise <= instant < d.next_sunrise), None),
        next(m for m in months if m.start <= instant < m.end),
        {name: (float(at[i]), float(speed[i])) for name, (at, speed) in outer.items()})
        for i, (instant, chart) in enumerate(zip(window.samples, charts))]
