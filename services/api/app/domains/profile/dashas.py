"""Life periods. A date depends on the birth time, so each comes with how far it could move."""
from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import Any

from app.domains.astronomy.birth_time import BirthWindow
from app.domains.astronomy.chart import EXALTATION, NAKSHATRAS, SIGN_LORDS, SIGNS, house_from, nakshatra_of
from app.domains.astronomy.vimshottari import CYCLE_YEARS, ORDER
from app.domains.profile.moment import Moment
from app.domains.profile.settle import same

YEAR_DAYS = 365.25
LEVELS = ("Mahadasha", "Antardasha", "Pratyantardasha", "Sookshma", "Prana")
_YEARS = dict(ORDER)
_NAMES = [name for name, _ in ORDER]
_STAR = 360 / 27

# Lord, years, and the stars it covers from Ardra, with Abhijit after Uttara Ashadha (Parashara 46.17-22).
_ASHTOTTARI = (("Sun", 6), ("Moon", 15), ("Mars", 8), ("Mercury", 17), ("Saturn", 10), ("Jupiter", 19),
               ("Rahu", 12), ("Venus", 21))
_ASHTOTTARI_STARS = ((5, 6, 7, 8), (9, 10, 11), (12, 13, 14, 15), (16, 17, 18), (19, 20, "Abhijit", 21),
                     (22, 23, 24), (25, 26, 0, 1), (2, 3, 4))

# In order of length: Mangala one year, Sankata eight.
YOGINIS = (("Mangala", "Moon"), ("Pingala", "Sun"), ("Dhanya", "Jupiter"), ("Bhramari", "Mars"),
           ("Bhadrika", "Mercury"), ("Ulka", "Saturn"), ("Siddha", "Venus"), ("Sankata", "Rahu"))


class UnknownPeriod(ValueError):
    pass


def _in_order(lord: str) -> list[str]:
    first = _NAMES.index(lord)
    return _NAMES[first:] + _NAMES[:first]


def _split(lord: str, start: datetime, years: float) -> list[tuple[str, datetime, float]]:
    """Nine parts of a period, starting with its own lord."""
    parts, passed = [], 0.0
    for name in _in_order(lord):
        length = years * _YEARS[name] / CYCLE_YEARS
        parts.append((name, start + timedelta(days=passed * YEAR_DAYS), length))
        passed += length
    return parts


def _main(first: str, start: datetime) -> list[tuple[str, datetime, float]]:
    return _split(first, start, CYCLE_YEARS)


def _end(start: datetime, years: float) -> datetime:
    return start + timedelta(days=years * YEAR_DAYS)


def _day(moment: datetime) -> str:
    return moment.date().isoformat()


def _years_months_days(years: float) -> dict[str, int]:
    months, rest = divmod(years * 12, 1)
    return {"years": int(months // 12), "months": int(months % 12), "days": int(rest * 30)}


def _cycle_start(m: Moment) -> datetime:
    star, inside = divmod(m.chart.longitude["Moon"], _STAR)
    return m.instant - timedelta(days=inside / _STAR * ORDER[int(star) % 9][1] * YEAR_DAYS)


def _unavailable(possible: list[str]) -> dict[str, Any]:
    return {"available": False, "reason": "birth_time_needed", "possible_first_lords": possible}


def vimshottari(window: BirthWindow, moments: Sequence[Moment]) -> dict[str, Any]:
    stars = list(dict.fromkeys(nakshatra_of(m.chart.longitude["Moon"])[0] for m in moments))
    if len(stars) > 1:
        return _unavailable([ORDER[s % 9][0] for s in stars])
    first = ORDER[stars[0] % 9][0]
    starts = [_cycle_start(m) for m in moments]
    earliest, latest = min(starts), max(starts)
    section = {"available": True, "birth_nakshatra": NAKSHATRAS[stars[0]], "first_lord": first,
               "cycle_start_earliest": earliest.isoformat(), "cycle_start_latest": latest.isoformat(),
               "cycle_start": None, "date_uncertainty_days": round((latest - earliest) / timedelta(days=1)),
               "balance": None, "periods": None}
    if window.stated is None:
        return section
    index = window.samples.index(window.stated)
    start = starts[index]
    left = _YEARS[first] - (window.stated - start) / timedelta(days=YEAR_DAYS)
    return section | {
        "cycle_start": start.isoformat(),
        "date_uncertainty_days": round(max(start - earliest, latest - start) / timedelta(days=1)),
        "balance": {"total_years": left, **_years_months_days(left),
                    "start": _day(start), "end": _day(_end(start, _YEARS[first]))},
        "periods": [{"planet": lord, "years": round(years), "start": _day(begins), "end": _day(_end(begins, years)),
                     "sub_periods": [{"planet": sub, "start": _day(s), "end": _day(_end(s, y))}
                                     for sub, s, y in _split(lord, begins, years)]}
                    for lord, begins, years in _main(first, start)]}


def expand(section: dict[str, Any], path: Sequence[str]) -> list[dict[str, Any]]:
    """The nine periods inside a path such as Moon, Mercury. An empty path gives the main periods."""
    if not section["available"] or section["cycle_start"] is None:
        raise UnknownPeriod("Period dates need a birth time.")
    if len(path) >= len(LEVELS):
        raise UnknownPeriod("There is no level below Prana.")
    periods = _main(section["first_lord"], datetime.fromisoformat(section["cycle_start"]))
    for name in path:
        chosen = next((p for p in periods if p[0] == name), None)
        if chosen is None:
            raise UnknownPeriod(f"{name} is not a life-period planet.")
        periods = _split(*chosen)
    return [{"level": LEVELS[len(path)], "planet": lord, "start": start.isoformat(timespec="minutes"),
             "end": _end(start, years).isoformat(timespec="minutes")} for lord, start, years in periods]


def _running(first: str, start: datetime, at: datetime) -> list[tuple[str, datetime, float]]:
    chain, periods = [], _main(first, start)
    while len(chain) < len(LEVELS):
        now = next((p for p in periods if p[1] <= at < _end(p[1], p[2])), None)
        if now is None:
            break
        chain.append(now)
        periods = _split(*now)
    return chain


def current(section: dict[str, Any], at: datetime) -> list[dict[str, Any]]:
    """Periods running at a moment, down to the last level that the birth time can settle."""
    if not section["available"]:
        return []
    keys = ("cycle_start_earliest", "cycle_start", "cycle_start_latest")
    chains = [_running(section["first_lord"], datetime.fromisoformat(section[k]), at) for k in keys if section[k]]
    known = section["cycle_start"] is not None
    found = []
    for level, options in zip(LEVELS, zip(*chains)):
        if len({lord for lord, _, _ in options}) > 1:
            break
        lord, start, years = options[1] if known else options[0]
        found.append({"level": level, "planet": lord,
                      "start": _day(start) if known else None, "end": _day(_end(start, years)) if known else None})
    return found


def _ashtottari_at(longitude: float) -> tuple[int, float]:
    """The lord's index, and how much of its period has passed."""
    star, inside = divmod(longitude, _STAR)
    star = int(star) % 27
    abhijit = _STAR / 4
    if star == 20 and inside >= 3 * abhijit:
        star, share = "Abhijit", (inside - 3 * abhijit) / (abhijit + _STAR / 15)
    elif star == 20:
        share = inside / (3 * abhijit)
    elif star == 21 and inside < _STAR / 15:
        star, share = "Abhijit", (inside + abhijit) / (abhijit + _STAR / 15)
    elif star == 21:
        share = (inside - _STAR / 15) / (_STAR * 14 / 15)
    else:
        share = inside / _STAR
    index = next(i for i, stars in enumerate(_ASHTOTTARI_STARS) if star in stars)
    stars = _ASHTOTTARI_STARS[index]
    return index, (stars.index(star) + share) / len(stars)


def ashtottari(window: BirthWindow, moments: Sequence[Moment]) -> dict[str, Any]:
    found = [_ashtottari_at(m.chart.longitude["Moon"]) for m in moments]
    lords = list(dict.fromkeys(i for i, _ in found))
    # Parashara recommends it only when Rahu, outside the ascendant, is in an angle or trine from its lord.
    suits = same(m.house("Rahu") != 1 and house_from(m.chart.sign(m.lord(1)), m.chart.sign("Rahu"))
                 in (1, 4, 5, 7, 9, 10) for m in moments)
    if len(lords) > 1 or window.stated is None:
        return _unavailable([_ASHTOTTARI[i][0] for i in lords]) | {"recommended_for_chart": suits}
    first, passed = found[window.samples.index(window.stated)]
    begins = window.stated - timedelta(days=passed * _ASHTOTTARI[first][1] * YEAR_DAYS)
    periods = []
    for step in range(8):
        lord, years = _ASHTOTTARI[(first + step) % 8]
        periods.append({"planet": lord, "years": years, "start": _day(begins), "end": _day(_end(begins, years))})
        begins = _end(begins, years)
    return {"available": True, "recommended_for_chart": suits, "periods": periods}


def yogini(window: BirthWindow, moments: Sequence[Moment]) -> dict[str, Any]:
    """Eight periods of one to eight years, three times over (Parashara 46.195-199)."""
    places = [divmod(m.chart.longitude["Moon"], _STAR) for m in moments]
    firsts = list(dict.fromkeys((int(star) + 3) % 8 for star, _ in places))
    if len(firsts) > 1 or window.stated is None:
        return {"available": False, "reason": "birth_time_needed", "possible_first": [YOGINIS[i][0] for i in firsts]}
    first, inside = firsts[0], places[window.samples.index(window.stated)][1]
    begins = window.stated - timedelta(days=inside / _STAR * (first + 1) * YEAR_DAYS)
    periods = []
    for turn in range(24):
        index = (first + turn) % 8
        years, parts, passed = index + 1, [], 0.0
        for n in range(8):
            name, planet = YOGINIS[(index + n) % 8]
            length = years * ((index + n) % 8 + 1) / 36
            parts.append({"yogini": name, "planet": planet, "start": _day(_end(begins, passed)),
                          "end": _day(_end(begins, passed + length))})
            passed += length
        periods.append({"yogini": YOGINIS[index][0], "planet": YOGINIS[index][1], "years": years,
                        "start": _day(begins), "end": _day(_end(begins, years)), "sub_periods": parts})
        begins = _end(begins, years)
    return {"available": True, "periods": periods}


_FORWARD = (0, 1, 2, 6, 7, 8)


def _chara_years(m: Moment, sign: int) -> int:
    """Parashara 46.155-167. Scorpio and Aquarius have a node as second lord."""
    planets = m.chart.longitude

    def count(p):
        place = m.chart.sign(p)
        return ((place - sign) % 12 if sign in _FORWARD else (sign - place) % 12) or 12

    lord = SIGN_LORDS[sign]
    node = {7: "Ketu", 10: "Rahu"}.get(sign)
    if node:
        homes = [m.chart.sign(p) == sign for p in (lord, node)]
        if all(homes):
            return 12
        if any(homes):
            lord = node if homes[0] else lord
        else:
            def rank(p):
                place = m.chart.sign(p)
                company = sum(m.chart.sign(o) == place for o in planets if o != p)
                # When the signs are equally strong, the longer count is used.
                return (EXALTATION.get(p) == place, company, place % 3, count(p))
            lord = max((lord, node), key=rank)
    place = m.chart.sign(lord)
    years = count(lord)
    if lord in EXALTATION:
        years += (place == EXALTATION[lord]) - (place == (EXALTATION[lord] + 6) % 12)
    return min(years, 12)


def chara(window: BirthWindow, moments: Sequence[Moment]) -> dict[str, Any]:
    """Jaimini's sign periods, kept separate from the planet periods."""
    def plan(m):
        rising = m.chart.sign("Lagna")
        step = 1 if (rising + 8) % 12 in _FORWARD else -1
        return tuple((s, _chara_years(m, s)) for s in ((rising + step * n) % 12 for n in range(12)))

    agreed = same(plan(m) for m in moments)
    if agreed is None or window.stated is None:
        return {"available": False, "reason": "birth_time_needed"}
    begins, periods = window.stated, []
    for sign, years in agreed:
        # Twelve equal parts from the next sign on, ending with its own, in the direction its ninth sign gives.
        step = 1 if (sign + 8) % 12 in _FORWARD else -1
        parts = [(SIGNS[(sign + step * (n + 1)) % 12], _end(begins, years * n / 12), _end(begins, years * (n + 1) / 12))
                 for n in range(12)]
        periods.append({"sign": SIGNS[sign], "years": years, "start": _day(begins), "end": _day(_end(begins, years)),
                        "sub_periods": [{"sign": s, "start": _day(a), "end": _day(b)} for s, a, b in parts]})
        begins = _end(begins, years)
    return {"available": True, "periods": periods}
