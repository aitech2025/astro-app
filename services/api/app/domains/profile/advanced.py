"""Jaimini factors, special ascendants and functional roles. Kept apart from the Parashari sections."""
from typing import Any

from app.domains.astronomy.chart import SIGN_LORDS, SIGNS, house_from, sign_of
from app.domains.astronomy.ephemeris import PLANETS
from app.domains.profile.moment import Moment
from app.domains.profile.tables import owned_signs
from app.domains.profile.vargas import varga_of

KARAKAS = ("Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka", "Putrakaraka", "Gnatikaraka",
           "Darakaraka")
# The same for everyone.
STHIRA_KARAKAS = dict(zip(KARAKAS, ("Sun", "Mercury", "Mars", "Moon", "Jupiter", "Saturn", "Venus")))
_KALAS = {"Sun": 30, "Moon": 16, "Mars": 6, "Mercury": 8, "Jupiter": 10, "Venus": 12, "Saturn": 1}


def _arudha(m: Moment, house: int) -> int:
    """As far from the lord as the lord is from the house (Parashara 29.1-5)."""
    start = (m.chart.sign("Lagna") + house - 1) % 12
    distance = (m.chart.sign(SIGN_LORDS[start]) - start) % 12
    pada = (start + 2 * distance) % 12
    # It never falls in the house itself or the seventh from it: take the tenth from there.
    return (pada + 9) % 12 if (pada - start) % 6 == 0 else pada


def _since_sunrise(m: Moment, degrees_per_minute: float) -> float | None:
    if m.day is None:
        return None
    minutes = (m.instant - m.day.sunrise).total_seconds() / 60
    return (m.day.sun_at_sunrise + minutes * degrees_per_minute) % 360


def _varnada(rising: int, hora: int) -> int:
    """Parashara 5.10-13. Odd signs count from Aries, even signs back from Pisces."""
    one, other = ((12 - s if s % 2 else s + 1) for s in (rising, hora))
    count = one + other if rising % 2 == hora % 2 else abs(one - other)
    count = (count - 1) % 12 + 1
    return count - 1 if count % 2 else 12 - count


def _point(longitude: float | None) -> dict[str, Any]:
    return {"sign": longitude if longitude is None else SIGNS[sign_of(longitude)],
            "degree": longitude if longitude is None else longitude % 30}


def advanced(m: Moment) -> dict[str, Any]:
    chart, rising = m.chart, m.chart.sign("Lagna")
    ranked = sorted(PLANETS, key=lambda p: -(chart.longitude[p] % 30))
    soul = ranked[0]
    hora = _since_sunrise(m, 0.5)
    kalas = sum(_KALAS[chart.lord_of_house(9, start)] for start in ("Lagna", "Moon"))
    badhaka = (11, 9, 7)[rising % 3]
    lords = {p: {house_from(rising, s) for s in owned_signs(p)} for p in PLANETS}
    return {
        "chara_karakas": [{"karaka": k, "planet": p, "degree": chart.longitude[p] % 30}
                          for k, p in zip(KARAKAS, ranked)],
        "sthira_karakas": [{"karaka": k, "planet": p} for k, p in STHIRA_KARAKAS.items()],
        "karakamsha": SIGNS[varga_of(chart.longitude[soul], 9)[0]],
        "swamsha": SIGNS[varga_of(chart.ascendant, 9)[0]],
        "arudhas": [{"house": h, "sign": SIGNS[_arudha(m, h)]} for h in range(1, 13)],
        "arudha_lagna": SIGNS[_arudha(m, 1)], "upapada_lagna": SIGNS[_arudha(m, 12)],
        "indu_lagna": SIGNS[(chart.sign("Moon") + (kalas - 1) % 12) % 12],
        "bhava_lagna": _point(_since_sunrise(m, 0.25)), "hora_lagna": _point(hora),
        "ghati_lagna": _point(_since_sunrise(m, 1.25)),
        "varnada_lagna": None if hora is None else SIGNS[_varnada(rising, sign_of(hora))],
        "badhaka": {"house": badhaka, "planet": m.lord(badhaka)},
        "maraka_planets": sorted({m.lord(2), m.lord(7)}),
        "yogakaraka_planets": sorted(p for p, h in lords.items() if h & {4, 7, 10} and h & {5, 9}),
    }
