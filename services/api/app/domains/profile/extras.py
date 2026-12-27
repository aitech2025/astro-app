"""Further tables that printed horoscopes carry. Nothing here feeds a rule or another calculation."""
from datetime import date, timedelta
from itertools import combinations
from typing import Any

from app.domains.astronomy.chart import ENEMIES, FRIENDS, NAKSHATRAS, SIGNS, house_from, nakshatra_of, sign_of
from app.domains.astronomy.ephemeris import PLANETS
from app.domains.profile.moment import Moment
from app.domains.profile.strength import equatorial

# Name, angle, how far from exact still counts, and the strength when exact (general Western practice).
_WESTERN = (("Conjunction", 0, 15, 10), ("Opposition", 180, 15, 10), ("Trine", 120, 6, 3), ("Square", 90, 6, 3),
            ("Sextile", 60, 6, 3), ("Semi-square", 45, 1, 1), ("Nonile", 40, 1, 1), ("Quintile", 72, 1, 1),
            ("Sesquiquadrate", 135, 1, 1), ("Quincunx", 150, 1, 1))

# Lal Kitab's 35-year round: planet, years, and the three planets that share them (general practice).
_LAL_KITAB = (("Saturn", 6, ("Rahu", "Mercury", "Saturn")), ("Rahu", 6, ("Mars", "Ketu", "Rahu")),
              ("Ketu", 3, ("Saturn", "Rahu", "Ketu")), ("Jupiter", 6, ("Ketu", "Jupiter", "Sun")),
              ("Sun", 2, ("Sun", "Moon", "Mars")), ("Moon", 1, ("Jupiter", "Sun", "Moon")),
              ("Venus", 3, ("Mars", "Sun", "Moon")), ("Mars", 6, ("Mars", "Saturn", "Venus")),
              ("Mercury", 2, ("Moon", "Mars", "Jupiter")))


def friendships(m: Moment) -> list[dict[str, str]]:
    """Every pair's natural, temporary and combined relation (Parashara 3.55-58)."""
    rows = []
    for planet in PLANETS:
        for other in PLANETS:
            if other != planet:
                near = house_from(m.chart.sign(planet), m.chart.sign(other)) in (2, 3, 4, 10, 11, 12)
                rows.append({"name": f"{planet}-{other}", "planet": planet, "other": other,
                             "natural": "friend" if other in FRIENDS[planet] else
                             "enemy" if other in ENEMIES[planet] else "neutral",
                             "temporary": "friend" if near else "enemy", "combined": m.relation(planet, other)})
    return rows


def outer_planets(m: Moment) -> list[dict[str, Any]]:
    rows = []
    for name, (x, speed) in m.outer.items():
        star, pada = nakshatra_of(x)
        rows.append({"name": name, "sign": SIGNS[sign_of(x)], "longitude": x, "degree": x % 30,
                     "nakshatra": NAKSHATRAS[star], "nakshatra_pada": pada,
                     "house": house_from(m.chart.sign("Lagna"), sign_of(x)), "retrograde": speed < 0})
    return rows


def _aspect(gap: float) -> dict[str, Any] | None:
    for name, angle, orb, weight in _WESTERN:
        if abs(gap - angle) < orb:
            return {"aspect": name, "from_exact": abs(gap - angle), "strength": weight * (1 - abs(gap - angle) / orb)}
    return None


def western_aspects(m: Moment, middles: list[float]) -> dict[str, list[dict[str, Any]]]:
    """Between planets, and from planets to the Sripati house middles."""
    at = m.chart.longitude | {name: x for name, (x, _) in m.outer.items()}

    def found(pairs):
        return [{"from": a, "to": b, **hit} for a, x, b, y in pairs if (hit := _aspect(abs((x - y + 180) % 360 - 180)))]

    return {"planets": found((a, at[a], b, at[b]) for a, b in combinations(at, 2) if (a, b) != ("Rahu", "Ketu")),
            "houses": found((p, x, house, middle) for p, x in at.items() for house, middle in enumerate(middles, 1))}


def astronomy(m: Moment) -> dict[str, Any]:
    """Figures behind the chart, for anyone checking it by hand."""
    day = m.day
    right_ascension, _ = equatorial(m, m.midheaven, 0)
    return {"julian_day": m.instant.timestamp() / 86400 + 2440587.5, "obliquity_degrees": m.obliquity,
            "sidereal_time_hours": right_ascension % 360 / 15,
            "western_sun_sign": SIGNS[sign_of((m.chart.longitude["Sun"] + m.ayanamsha) % 360)],
            "day_length_hours": None if day is None else (day.sunset - day.sunrise) / timedelta(hours=1),
            "ghatis_since_sunrise": None if day is None else (m.instant - day.sunrise) / timedelta(minutes=24)}


def _birthday(born: date, age: int, months: int = 0) -> str:
    """The anniversary. 29 February falls on 1 March in other years."""
    month = born.month - 1 + months
    year, month = born.year + age + month // 12, month % 12 + 1
    try:
        return date(year, month, born.day).isoformat()
    except ValueError:
        return (date(year, month, 28) + timedelta(days=4)).replace(day=1).isoformat()


def lal_kitab_houses(m: Moment) -> list[dict[str, Any]]:
    """A separate modern system: signs are dropped, and houses run from the ascendant as if it were Aries."""
    return [{"name": p, "house": m.house(p)} for p in m.chart.longitude]


def lal_kitab_periods(born: date) -> list[dict[str, Any]]:
    """The round is the same for everyone and starts on the day of birth."""
    periods, age = [], 0
    for turn in range(27):
        planet, years, shared = _LAL_KITAB[turn % 9]
        step = years * 4
        periods.append({"planet": planet, "start": _birthday(born, age), "end": _birthday(born, age + years),
                        "sub_periods": [{"planet": p, "start": _birthday(born, age, step * n),
                                         "end": _birthday(born, age, step * (n + 1))} for n, p in enumerate(shared)]})
        age += years
    return periods
