"""Everything one possible birth moment gives: identity, planets, houses and derived attributes."""
from itertools import combinations
from typing import Any
from zoneinfo import ZoneInfo

from app.domains.astronomy.chart import EXALTATION, NAKSHATRAS, SIGN_LORDS, SIGNS, nakshatra_of
from app.domains.astronomy.vimshottari import ORDER
from app.domains.profile.advanced import advanced
from app.domains.profile.extras import astronomy, friendships, lal_kitab_houses, outer_planets, western_aspects
from app.domains.profile.moment import Moment
from app.domains.profile.panchanga import panchanga
from app.domains.profile.strength import ashtakavarga, bhava_bala, in_moolatrikona, other_strengths, shadbala, wars
from app.domains.profile.tables import (
    ASPECTS, ELEMENTS, GHATAK, HOUSES, MODALITIES, NAKSHATRA_FACTS, NODES, PLANET_SANSKRIT, SIGN_SANSKRIT, VARNAS,
    nadi_of, owned_signs, paya_of, vashya_of)
from app.domains.profile.vargas import divisional_charts, is_pushkara, varga_of
from app.domains.profile.yogas import find_yogas

# Mean daily motion in degrees. A planet slower than a tenth of this counts as stationary.
_MEAN_MOTION = {"Mars": 0.524, "Mercury": 0.9856, "Venus": 0.9856, "Jupiter": 0.083, "Saturn": 0.0335}
SANDHI_DEGREES = 1.0

# General practice, by ascendant lord. Directions are from Brihat Jataka II.5.
_LUCKY = {"Sun": (1, "Sunday", "Red or orange", "East"), "Moon": (2, "Monday", "White", "North-west"),
          "Mars": (9, "Tuesday", "Red", "South"), "Mercury": (5, "Wednesday", "Green", "North"),
          "Jupiter": (3, "Thursday", "Yellow", "North-east"), "Venus": (6, "Friday", "White or pastel", "South-east"),
          "Saturn": (8, "Saturday", "Blue or black", "West")}


def _sign(prefix: str, sign: int) -> dict[str, str]:
    return {f"{prefix}_sign": SIGNS[sign], f"{prefix}_sign_sanskrit": SIGN_SANSKRIT[sign],
            f"{prefix}_sign_lord": SIGN_LORDS[sign], f"{prefix}_sign_element": ELEMENTS[sign % 4],
            f"{prefix}_sign_modality": MODALITIES[sign % 3]}


def identity(m: Moment) -> dict[str, Any]:
    star, pada = nakshatra_of(m.chart.longitude["Moon"])
    return {
        **_sign("moon", m.chart.sign("Moon")), **_sign("ascendant", m.chart.sign("Lagna")),
        **_sign("sun", m.chart.sign("Sun")),
        "nakshatra": NAKSHATRAS[star], "nakshatra_pada": pada, "nakshatra_lord": ORDER[star % 9][0],
        **{f"nakshatra_{key}": value for key, value in NAKSHATRA_FACTS[star].items()},
        "nakshatra_nadi": nadi_of(star), "moon_sign_varna": VARNAS[m.chart.sign("Moon") % 4],
        "moon_sign_vashya": vashya_of(m.chart.longitude["Moon"])}


def _dignity(m: Moment, planet: str) -> str:
    sign = m.chart.sign(planet)
    if in_moolatrikona(m, planet):
        return "moolatrikona"
    if sign == EXALTATION[planet]:
        return "exalted"
    if sign == (EXALTATION[planet] + 6) % 12:
        return "debilitated"
    return m.relation_to_sign(planet, sign)


def _motion(m: Moment, planet: str) -> str:
    speed = m.chart.speed[planet]
    if abs(speed) < _MEAN_MOTION.get(planet, 0) / 10:
        return "stationary"
    return "retrograde" if speed < 0 else "direct"


def planet_rows(m: Moment) -> list[dict[str, Any]]:
    rows = []
    for planet, x in m.chart.longitude.items():
        sign, (star, pada), node = m.chart.sign(planet), nakshatra_of(x), planet in NODES
        rows.append({
            "name": planet, "sanskrit": PLANET_SANSKRIT[planet],
            "sign": SIGNS[sign], "sign_lord": SIGN_LORDS[sign], "longitude": x,
            "nakshatra": NAKSHATRAS[star], "nakshatra_pada": pada, "nakshatra_lord": ORDER[star % 9][0],
            "house": m.house(planet), "speed": m.chart.speed[planet], "latitude": m.latitude[planet],
            "retrograde": m.chart.speed[planet] < 0, "motion": _motion(m, planet),
            # Traditions differ on these for Rahu and Ketu, so they are left empty.
            "combust": None if node or planet == "Sun" else m.chart.is_combust(planet),
            "dignity": None if node else _dignity(m, planet),
            "exalted": None if node else sign == EXALTATION[planet],
            "debilitated": None if node else sign == (EXALTATION[planet] + 6) % 12,
            "own_sign": None if node else sign in owned_signs(planet),
            "moolatrikona": None if node else in_moolatrikona(m, planet),
            "vargottama": varga_of(x, 9)[0] == sign, "pushkara_navamsa": is_pushkara(x),
            "sandhi": min(x % 30, 30 - x % 30) < SANDHI_DEGREES,
            "aspected_houses": [(m.house(planet) + step - 2) % 12 + 1 for step in ASPECTS.get(planet, (7,))],
            "aspected_planets": [p for p in m.chart.longitude if m.aspects(planet, p)]})
    return rows


def _pairs(m: Moment) -> dict[str, Any]:
    pairs = list(combinations(m.chart.longitude, 2))
    return {"conjunctions": [list(p) for p in pairs if m.together(*p)],
            # Rahu and Ketu are always opposite, which says nothing about a chart.
            "mutual_aspects": [[a, b] for a, b in pairs
                               if (a, b) != NODES and m.aspects(a, b) and m.aspects(b, a)],
            "planetary_wars": wars(m)}


def _bhava_chalit(m: Moment) -> list[dict[str, Any]]:
    """Sripati houses: the ascendant and midheaven are midpoints, and each quarter is cut in three."""
    asc, mc = m.chart.ascendant, m.midheaven
    lower, upper = (mc + 180 - asc) % 360 / 3, (asc - mc) % 360 / 3
    first = [asc + lower * n for n in range(3)] + [mc + 180 + upper * n for n in range(3)]
    middles = [x % 360 for x in first + [x + 180 for x in first]]
    starts = [(a + (b - a) % 360 / 2) % 360 for a, b in zip(middles[-1:] + middles[:-1], middles)]
    return [{"house": n + 1, "start": starts[n], "middle": middles[n], "end": starts[(n + 1) % 12],
             "planets": [p for p, x in m.chart.longitude.items()
                         if (x - starts[n]) % 360 < (starts[(n + 1) % 12] - starts[n]) % 360]}
            for n in range(12)]


def houses(m: Moment, strengths: list[dict[str, Any]], points: dict[str, Any]) -> list[dict[str, Any]]:
    rupas = {row["planet"]: row["rupas"] for row in strengths}
    rows = []
    for n, (name, topics, karakas) in enumerate(HOUSES):
        sign = (m.chart.sign("Lagna") + n) % 12
        there = [p for p in m.chart.longitude if m.chart.sign(p) == sign]
        rows.append({
            "house": n + 1, "name": name, "significations": topics, "significators": list(karakas),
            "sign": SIGNS[sign], "lord": SIGN_LORDS[sign], "lord_in_house": m.house(SIGN_LORDS[sign]),
            "start": sign * 30.0, "middle": sign * 30.0 + 15, "end": sign * 30.0 + 30,
            "planets": there, "empty": not there,
            "aspecting_planets": [p for p in m.chart.longitude if m.aspects_sign(p, sign)],
            "strength": {"lord_rupas": rupas[SIGN_LORDS[sign]],
                         "ashtakavarga_points": points["sarvashtakavarga"][sign]}})
    return rows


def _lucky(m: Moment) -> dict[str, Any]:
    lord, rising = m.lord(1), m.chart.sign("Lagna")
    number, day, colour, direction = _LUCKY[lord]
    star = nakshatra_of(m.chart.longitude["Moon"])[0]
    return {"favourable_planet": lord, "number": number, "day": day, "colour": colour, "direction": direction,
            "favourable_signs": [SIGNS[(rising + n) % 12] for n in (4, 8)],
            "favourable_nakshatras": [NAKSHATRAS[(star + n) % 27] for n in range(27) if n % 9 in (1, 3, 5, 7, 8)],
            "paya": paya_of(star), "unfavourable": GHATAK[m.chart.sign("Moon")],
            # Needs its own review, and must never read as something to buy.
            "withheld": ["gemstone"]}


def facts(m: Moment, zone: ZoneInfo, allow_draft_rules: bool) -> dict[str, Any]:
    strengths, points, chalit = shadbala(m), ashtakavarga(m), _bhava_chalit(m)
    middles = [row["middle"] for row in chalit]
    found = {
        "identity": identity(m), "panchanga": panchanga(m, zone), "planets": planet_rows(m),
        "conditions": _pairs(m),
        "ascendant": {"longitude": m.chart.ascendant, "sign": SIGNS[m.chart.sign("Lagna")],
                      "nakshatra": NAKSHATRAS[nakshatra_of(m.chart.ascendant)[0]],
                      "nakshatra_pada": nakshatra_of(m.chart.ascendant)[1]},
        "houses": houses(m, strengths, points), "bhava_chalit": chalit,
        "bhava_bala": bhava_bala(m, middles, strengths), "friendships": friendships(m),
        "outer_planets": outer_planets(m), "western_aspects": western_aspects(m, middles), "astronomy": astronomy(m),
        "divisional_charts": divisional_charts(m.chart),
        "shadbala": strengths, "other_strengths": other_strengths(m), "ashtakavarga": points,
        "advanced": advanced(m), "ayanamsha": m.ayanamsha}
    if allow_draft_rules:
        found |= {"yogas": find_yogas(m), "traditional": _lucky(m), "lal_kitab": lal_kitab_houses(m)}
    return found


def sensitive_facts(m: Moment, zone: ZoneInfo) -> dict[str, Any]:
    """The headline facts, to test how firmly a stated time holds them."""
    almanac = panchanga(m, zone)
    flat = {f"identity.{k}": v for k, v in identity(m).items()}
    flat |= {f"panchanga.{k}": almanac[k] for k in ("tithi", "nitya_yoga", "karana", "vara", "born_by")}
    for planet, x in m.chart.longitude.items():
        flat |= {f"planets.{planet}.sign": SIGNS[m.chart.sign(planet)], f"planets.{planet}.house": m.house(planet)}
    flat |= {f"divisional_charts.D{n}.ascendant": SIGNS[varga_of(m.chart.ascendant, n)[0]] for n in (7, 9, 10, 60)}
    return flat

