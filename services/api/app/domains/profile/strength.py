"""Planet strengths. Six-fold strength follows Parashara 27; other choices are in architecture/VEDIC-PROFILE.md."""
from datetime import date
from typing import Any

import numpy as np

from app.domains.astronomy.ashtakavarga import BENEFIC_PLACES, benefic_points
from app.domains.astronomy.chart import EXALTATION, SIGN_LORDS, SIGNS, house_from
from app.domains.astronomy.ephemeris import PLANETS
from app.domains.profile.moment import Moment
from app.domains.profile.panchanga import weekday
from app.domains.profile.tables import WEEKDAYS
from app.domains.profile.vargas import CHARTS, varga_of

DEEP_EXALTATION = {"Sun": 10, "Moon": 3, "Mars": 28, "Mercury": 15, "Jupiter": 5, "Venus": 27, "Saturn": 20}
# Degrees of the sign that count as moolatrikona (Parashara 3.51-54). The sign is in chart.MOOLATRIKONA.
MOOLATRIKONA_SPAN = {"Sun": (4, 0, 20), "Moon": (1, 3, 30), "Mars": (0, 0, 12), "Mercury": (5, 15, 20),
                     "Jupiter": (8, 0, 10), "Venus": (6, 0, 15), "Saturn": (10, 0, 20)}
REQUIRED = {"Sun": 390, "Moon": 360, "Mars": 300, "Mercury": 420, "Jupiter": 390, "Venus": 330, "Saturn": 300}
_NATURAL = {"Saturn": 1, "Mars": 2, "Mercury": 3, "Jupiter": 4, "Venus": 5, "Moon": 6, "Sun": 7}
_VARGA_POINTS = {"own": 30, "great_friend": 20, "friend": 15, "neutral": 10, "enemy": 4, "great_enemy": 2}
_HORA_ORDER = ("Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter", "Mars")
_DAY_THIRDS, _NIGHT_THIRDS = ("Mercury", "Sun", "Saturn"), ("Moon", "Venus", "Mars")
_MALE, _FEMALE = ("Sun", "Mars", "Jupiter"), ("Moon", "Venus")
# Days since the Creation epoch on 1 January 1860, as counted by Burgess and cited at Parashara 27.13.
_AHARGANA_1860 = 714404108573
# Mean longitude of date and its rate per century: heliocentric, and geocentric for the Sun.
_MEAN = {"Sun": (280.466457, 36000.7698278), "Mercury": (252.250906, 149474.0722491),
         "Venus": (181.979801, 58519.2130302), "Mars": (355.433, 19141.6964471),
         "Jupiter": (34.351519, 3036.3027748), "Saturn": (50.077444, 1223.5110686)}

_VIMSHOPAKA = {
    "shadvarga": {1: 6, 2: 2, 3: 4, 9: 5, 12: 2, 30: 1},
    "shodashavarga": {n: {1: 3.5, 2: 1, 3: 1, 9: 3, 16: 2, 30: 1, 60: 4}.get(n, 0.5) for n, *_ in CHARTS}}
_VIMSHOPAKA_POINTS = {"own": 20, "great_friend": 18, "friend": 15, "neutral": 10, "enemy": 7, "great_enemy": 5}


def _arc(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def in_moolatrikona(m: Moment, planet: str) -> bool:
    sign, low, high = MOOLATRIKONA_SPAN[planet]
    return m.chart.sign(planet) == sign and low <= m.chart.longitude[planet] % 30 < high


def uchcha(m: Moment, planet: str) -> float:
    return _arc(m.chart.longitude[planet], EXALTATION[planet] * 30 + DEEP_EXALTATION[planet] + 180) / 3


def _sthana(m: Moment, planet: str) -> dict[str, float]:
    x = m.chart.longitude[planet]
    vargas = sum(45 if n == 1 and in_moolatrikona(m, planet)
                 else _VARGA_POINTS[m.relation_to_sign(planet, varga_of(x, n)[0])] for n in (1, 2, 3, 7, 9, 12, 30))
    even = planet in _FEMALE
    third = 0 if planet in _MALE else 1 if planet in _FEMALE else 2
    return {"uchcha": uchcha(m, planet), "saptavargaja": vargas,
            "ojhayugma": 15 * sum(varga_of(x, n)[0] % 2 == even for n in (1, 9)),
            "kendradi": (60, 30, 15)[(m.house(planet) - 1) % 3],
            "drekkana": 15 * (int(x % 30 // 10) == third)}


def dig(m: Moment, planet: str) -> float:
    weakest = {"Sun": m.midheaven + 180, "Mars": m.midheaven + 180, "Jupiter": m.chart.ascendant + 180,
               "Mercury": m.chart.ascendant + 180, "Moon": m.midheaven, "Venus": m.midheaven,
               "Saturn": m.chart.ascendant}[planet]
    return _arc(m.chart.longitude[planet], weakest) / 3


def equatorial(m: Moment, longitude: float, latitude: float) -> tuple[float, float]:
    """Right ascension and declination, in degrees, from sidereal ecliptic coordinates."""
    lon, lat, eps = np.radians([longitude + m.ayanamsha, latitude, m.obliquity])
    ra = np.arctan2(np.sin(lon) * np.cos(eps) - np.tan(lat) * np.sin(eps), np.cos(lon))
    dec = np.arcsin(np.sin(lat) * np.cos(eps) + np.cos(lat) * np.sin(eps) * np.sin(lon))
    return float(np.degrees(ra)), float(np.degrees(dec))


def ayana(m: Moment, planet: str) -> float:
    """Strength from declination, before the Sun's is doubled in the time strength."""
    _, declination = equatorial(m, m.chart.longitude[planet], m.latitude[planet])
    if planet == "Mercury":
        declination = abs(declination)
    elif planet in ("Moon", "Saturn"):
        declination = -declination
    return (23.45 + declination) / 46.9 * 60


def paksha(m: Moment, planet: str) -> float:
    """The Moon always gains as it brightens. It is counted once more as its motional strength."""
    bright = _arc(m.chart.longitude["Moon"], m.chart.longitude["Sun"]) / 3
    return 60 - bright if planet != "Moon" and planet in m.chart.malefics() else bright


def _period_lords(m: Moment) -> dict[str, str | None]:
    """Lords of the year, month, day and hour in the traditional day count."""
    if m.day is None:
        return dict.fromkeys(("abda", "masa", "vara", "hora"))
    count = _AHARGANA_1860 + (m.day.date - date(1860, 1, 1)).days
    named = [w[2] for w in WEEKDAYS]
    part = (m.instant - m.day.sunrise) / (m.day.next_sunrise - m.day.sunrise)
    day_lord = named[weekday(m)]
    return {"abda": named[(count // 360 * 3 + 1) % 7 - 1], "masa": named[(count // 30 * 2 + 1) % 7 - 1],
            "vara": day_lord, "hora": _HORA_ORDER[(_HORA_ORDER.index(day_lord) + int(part * 24)) % 7]}


def _kala(m: Moment, planet: str) -> dict[str, float | None]:
    sun_ra, _ = equatorial(m, m.chart.longitude["Sun"], 0)
    noon_ra, _ = equatorial(m, m.midheaven, 0)
    from_noon = _arc(noon_ra, sun_ra)
    lords = _period_lords(m)
    if m.day is None:
        third = None
    elif m.born_by_day:
        third = _DAY_THIRDS[int((m.instant - m.day.sunrise) / (m.day.sunset - m.day.sunrise) * 3)]
    else:
        third = _NIGHT_THIRDS[int((m.instant - m.day.sunset) / (m.day.next_sunrise - m.day.sunset) * 3)]

    def lord(name, points):
        return None if lords[name] is None else points * (lords[name] == planet)

    return {"nathonnata": 60 if planet == "Mercury" else from_noon / 3 if planet in ("Moon", "Mars", "Saturn")
            else 60 - from_noon / 3,
            "paksha": paksha(m, planet),
            "tribhaga": 60 if planet == "Jupiter" else None if third is None else 60 * (third == planet),
            "abda": lord("abda", 15), "masa": lord("masa", 30), "vara": lord("vara", 45), "hora": lord("hora", 60),
            # The Sun's is doubled (translator's note to Parashara 27.15-17), and verse 18 counts it again as motion.
            "ayana": ayana(m, planet) * (2 if planet == "Sun" else 1)}


def _motion_arc(m: Moment, planet: str) -> float:
    """Distance from slowest motion: 0 to 180 degrees (Parashara 27.24-25 and 28.3-4)."""
    sun, x = m.chart.longitude["Sun"], m.chart.longitude[planet]
    if planet == "Sun":
        return _arc(sun + m.ayanamsha + 90, 0)
    if planet == "Moon":
        return _arc(x, sun)
    centuries = (m.instant.timestamp() / 86400 + 2440587.5 - 2451545) / 36525

    def mean(name):
        start, rate = _MEAN[name]
        return start + rate * centuries - m.ayanamsha

    inner = planet in ("Mercury", "Venus")
    own, fast = (mean("Sun"), mean(planet)) if inner else (mean(planet), mean("Sun"))
    middle = x + ((own - x + 180) % 360 - 180) / 2
    return _arc(fast, middle)


def cheshta(m: Moment, planet: str) -> float:
    if planet == "Sun":
        return ayana(m, planet)
    return paksha(m, planet) if planet == "Moon" else _motion_arc(m, planet) / 3


def sight(planet: str, gap: float) -> float:
    """Aspect strength out of 60 for an angle from the looking planet (Parashara 26.6-12)."""
    if gap < 30 or gap >= 300:
        value = 0
    elif gap < 60:
        value = (gap - 30) / 2
    elif gap < 90:
        value = gap - 45
    elif gap < 120:
        value = 30 + (120 - gap) / 2
    elif gap < 150:
        value = 150 - gap
    elif gap < 180:
        value = (gap - 150) * 2
    else:
        value = (300 - gap) / 2
    extra = {"Mars": (15, 90, 210), "Jupiter": (30, 120, 240), "Saturn": (45, 60, 270)}.get(planet)
    if extra and any(start <= gap < start + 30 for start in extra[1:]):
        value += extra[0]
    return min(value, 60)


def drik(m: Moment, planet: str) -> float:
    good = m.chart.benefics()
    return sum((1 if p in good else -1) * sight(p, (m.chart.longitude[planet] - m.chart.longitude[p]) % 360)
               for p in PLANETS if p != planet) / 4


def wars(m: Moment) -> list[dict[str, str]]:
    """Two star planets within a degree. The one further north wins."""
    stars = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")
    found = []
    for i, one in enumerate(stars):
        for other in stars[i + 1:]:
            if _arc(m.chart.longitude[one], m.chart.longitude[other]) < 1:
                winner, loser = sorted((one, other), key=lambda p: -m.latitude[p])
                found.append({"winner": winner, "loser": loser})
    return found


def shadbala(m: Moment) -> list[dict[str, Any]]:
    rows = []
    for planet in PLANETS:
        parts = {"sthana": _sthana(m, planet), "kala": _kala(m, planet)}
        totals = {name: None if None in group.values() else sum(group.values()) for name, group in parts.items()}
        six = {"sthana": totals["sthana"], "dig": dig(m, planet), "kala": totals["kala"],
               "cheshta": cheshta(m, planet), "naisargika": _NATURAL[planet] * 60 / 7, "drik": drik(m, planet)}
        total = None if None in six.values() else sum(six.values())
        rows.append({"planet": planet, **six, "parts": parts, "war": 0, "total": total})
    by_name = {r["planet"]: r for r in rows}
    before = {p: r["total"] for p, r in by_name.items()}
    for war in wars(m):
        if before["Sun"] is not None:
            gap = abs(before[war["winner"]] - before[war["loser"]])
            by_name[war["winner"]]["war"] += gap
            by_name[war["loser"]]["war"] -= gap
    for row in rows:
        needed, total = REQUIRED[row["planet"]], row["total"]
        total = None if total is None else total + row["war"]
        row |= {"total": total, "rupas": None if total is None else total / 60, "required_rupas": needed / 60,
                "percent_of_required": None if total is None else total / needed * 100}
    return rows


def _vimshopaka(m: Moment, planet: str, weights: dict[int, float]) -> float:
    total = 0.0
    for number, weight in weights.items():
        sign, _ = varga_of(m.chart.longitude[planet], number)
        kind = "own" if sign == EXALTATION[planet] else m.relation_to_sign(planet, sign)
        total += weight * _VIMSHOPAKA_POINTS[kind] / 20
    return total


def _conditions(m: Moment, planet: str, kind: str) -> list[str]:
    """The nine states of Parashara 45.7-10. More than one can hold, and the text does not rank them."""
    held = {"own": "Svastha (at ease)", "great_friend": "Pramudita (delighted)", "friend": "Shanta (calm)",
            "neutral": "Dina (subdued)", "enemy": "Duhkhita (distressed)", "great_enemy": "Khala (harsh)"}[kind]
    states = ["Dipta (radiant)" if m.chart.sign(planet) == EXALTATION[planet] else held]
    if any(m.together(planet, other) for other in m.chart.malefics() | {"Rahu", "Ketu"} if other != planet):
        states.append("Vikala (impaired)")
    if m.chart.is_combust(planet):
        states.append("Kopa (hidden by the Sun)")
    return states


def _avasthas(m: Moment, planet: str) -> dict[str, str]:
    """States by degree (Parashara 45.3) and by sign (45.5)."""
    fifth = int(m.chart.longitude[planet] % 30 // 6)
    sign = m.chart.sign(planet)
    if sign % 2:
        fifth = 4 - fifth
    kind = m.relation_to_sign(planet, sign)
    if kind == "own" or sign == EXALTATION[planet]:
        waking = "Jagrat (awake)"
    elif "enemy" in kind or sign == (EXALTATION[planet] + 6) % 12:
        waking = "Sushupti (asleep)"
    else:
        waking = "Swapna (dreaming)"
    third = int(m.chart.longitude[planet] % 30 // 10)
    by_third = ("Jagrat (awake)", "Swapna (dreaming)", "Sushupti (asleep)")[2 - third if sign % 2 else third]
    return {"by_third": by_third, "by_condition": _conditions(m, planet, kind),
            "by_degree": ("Bala (infant)", "Kumara (youthful)", "Yuva (adult)", "Vriddha (old)",
                          "Mrita (spent)")[fifth], "by_sign": waking}


def other_strengths(m: Moment) -> list[dict[str, Any]]:
    rows = []
    for planet in PLANETS:
        good = (uchcha(m, planet) + _motion_arc(m, planet) / 3) / 2
        rows.append({"planet": planet, "ishta_phala": good, "kashta_phala": 60 - good,
                     "vimshopaka": {k: _vimshopaka(m, planet, w) for k, w in _VIMSHOPAKA.items()},
                     "avasthas": _avasthas(m, planet)})
    return rows


def ashtakavarga(m: Moment) -> dict[str, Any]:
    """Points in each sign from Aries, for each planet and in total."""
    each = {p: [benefic_points(m.chart, p, sign) for sign in range(12)] for p in PLANETS}
    given_by = {p: {place: [int(house_from(m.chart.sign(place), sign) in houses) for sign in range(12)]
                    for place, houses in BENEFIC_PLACES[p].items()} for p in PLANETS}
    return {"signs": list(SIGNS), "bhinnashtakavarga": each, "prastarashtakavarga": given_by,
            "sarvashtakavarga": [sum(column) for column in zip(*each.values())]}


# Which angle each kind of sign is weakest at (Parashara 27.26-29): the 7th, 4th, ascendant or 10th house.
_BIPED, _QUADRUPED, _CENTIPEDE, _WATER = 7, 4, 1, 10


def _weakest_angle(middle: float) -> int:
    sign, first_half = int(middle // 30) % 12, middle % 30 < 15
    if sign == 8:
        return _BIPED if first_half else _QUADRUPED
    if sign == 9:
        return _QUADRUPED if first_half else _WATER
    return {2: _BIPED, 5: _BIPED, 6: _BIPED, 10: _BIPED, 0: _QUADRUPED, 1: _QUADRUPED, 4: _QUADRUPED,
            3: _CENTIPEDE, 7: _CENTIPEDE, 11: _WATER}[sign]


_RISES_HEAD_FIRST = (2, 4, 5, 6, 7, 10)
_RISES_BACK_FIRST = (0, 1, 3, 8, 9)


def bhava_bala(m: Moment, middles: list[float], strengths: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """House strength in points of a sixtieth of a rupa (Parashara 27.26-31). Birth at twilight is not separated."""
    totals = {row["planet"]: row["total"] for row in strengths}
    good = m.chart.benefics()
    rows = []
    for house, middle in enumerate(middles, 1):
        sign = int(middle // 30) % 12
        seen = {p: sight(p, (middle - m.chart.longitude[p]) % 360) for p in PLANETS}
        aspect = sum((1 if p in good else -1) * s for p, s in seen.items()) / 4 + seen["Mercury"] + seen["Jupiter"]
        there = [p for p in PLANETS if m.house(p) == house]
        occupants = sum(60 if p in ("Jupiter", "Mercury") else -60 if p in ("Saturn", "Mars", "Sun") else 0
                        for p in there)
        rising = None if m.born_by_day is None else \
            15 * (sign in (_RISES_HEAD_FIRST if m.born_by_day else _RISES_BACK_FIRST))
        parts = {"lord": totals[SIGN_LORDS[sign]], "direction": _arc(middle, middles[_weakest_angle(middle) - 1]) / 3,
                 "aspect": aspect, "occupants": occupants, "rising": rising}
        total = None if None in parts.values() else sum(parts.values())
        rows.append({"house": house, **parts, "total": total, "rupas": None if total is None else total / 60})
    return rows
