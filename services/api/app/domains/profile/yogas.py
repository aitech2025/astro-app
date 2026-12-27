"""Yogas and doshas. Each finding records its rule, exceptions, source and the placements behind it.

These are draft rules: no reviewer has approved them. They describe a pattern and predict nothing.
"""
from collections.abc import Callable
from dataclasses import dataclass
from itertools import combinations
from typing import Any

from app.domains.astronomy.chart import EXALTATION, SIGN_LORDS
from app.domains.astronomy.ephemeris import PLANETS
from app.domains.profile.moment import Moment
from app.domains.profile.tables import NODES, owned_signs

RELEASE = {"id": "vedic-yogas", "version": "0.1.0", "status": "draft"}
KENDRA, TRIKONA, TRIKA = (1, 4, 7, 10), (1, 5, 9), (6, 8, 12)
_STARS = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")

Evidence = list[dict[str, Any]]


@dataclass(frozen=True)
class Result:
    """No evidence means the yoga is absent. Exceptions that apply cancel it."""

    evidence: Evidence
    exceptions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Yoga:
    id: str
    name: str
    kind: str
    rule: str
    source: str
    # True when the rule was read in the named text; False when it is general practice awaiting a source.
    source_checked: bool
    find: Callable[[Moment], Result] | None
    exceptions: str = "None recorded."


def _seen(m: Moment, *planets: str, **more: Any) -> dict[str, Any]:
    return {"planets": list(planets), "houses": [m.house(p) for p in planets], **more}


def _exalted(m: Moment, p: str) -> bool:
    return p in EXALTATION and m.chart.sign(p) == EXALTATION[p]


def _fallen(m: Moment, p: str) -> bool:
    return p in EXALTATION and m.chart.sign(p) == (EXALTATION[p] + 6) % 12


def _own(m: Moment, p: str) -> bool:
    return m.chart.sign(p) in owned_signs(p)


def _from_moon(m: Moment, p: str) -> int:
    return m.chart.house(p, "Moon")


def _exchange(m: Moment, a: str, b: str) -> bool:
    return a != b and m.chart.sign(a) in owned_signs(b) and m.chart.sign(b) in owned_signs(a)


def _link(m: Moment, a: str, b: str) -> str | None:
    """The ways two lords can join (Parashara 34.11-12)."""
    if a == b:
        return None
    if _exchange(m, a, b):
        return "exchange signs"
    if m.together(a, b) and m.house(a) in KENDRA + TRIKONA:
        return "together in an angle or trine"
    return "aspect each other" if m.aspects(a, b) and m.aspects(b, a) else None


def _links(m: Moment, pairs) -> Evidence:
    found, seen = [], set()
    for (h1, a), (h2, b) in pairs:
        how = _link(m, a, b)
        if how and frozenset((a, b)) not in seen:
            seen.add(frozenset((a, b)))
            found.append(_seen(m, a, b, lords_of=[h1, h2], relation=how))
    return found


def _lords(m: Moment, houses) -> list[tuple[int, str]]:
    return [(h, m.lord(h)) for h in houses]


def _raja(m: Moment) -> Result:
    links = _links(m, [(a, b) for a in _lords(m, KENDRA) for b in _lords(m, (5, 9))])
    clean = [e for e in links if not any(m.lord(h) in e["planets"] for h in TRIKA)]
    return Result(clean or links, () if clean or not links else ("Every pair includes a lord of house 6, 8 or 12.",))


def _dharma_karma(m: Moment) -> Result:
    return Result(_links(m, [((9, m.lord(9)), (10, m.lord(10)))]))


def _dhana(m: Moment) -> Result:
    return Result(_links(m, combinations(_lords(m, (1, 2, 5, 9, 11)), 2)))


def _gaja_kesari(m: Moment) -> Result:
    if m.house("Jupiter") not in KENDRA and _from_moon(m, "Jupiter") not in KENDRA:
        return Result([])
    helpers = [p for p in m.chart.benefics() - {"Jupiter"} if m.together(p, "Jupiter") or m.aspects(p, "Jupiter")]
    if not helpers:
        return Result([])
    blocks = []
    if _fallen(m, "Jupiter"):
        blocks.append("Jupiter is debilitated.")
    if m.chart.is_combust("Jupiter"):
        blocks.append("Jupiter is combust.")
    if m.chart.dignity("Jupiter") == "inimical":
        blocks.append("Jupiter is in an enemy's sign.")
    return Result([_seen(m, "Jupiter", from_moon=_from_moon(m, "Jupiter"), supported_by=sorted(helpers))], tuple(blocks))


def _budha_aditya(m: Moment) -> Result:
    if not m.together("Sun", "Mercury"):
        return Result([])
    return Result([_seen(m, "Sun", "Mercury", relation="same sign", mercury_combust=m.chart.is_combust("Mercury"))])


def _chandra_mangala(m: Moment) -> Result:
    distance = _from_moon(m, "Mars")
    how = {1: "same sign", 7: "opposite signs"}.get(distance)
    return Result([_seen(m, "Moon", "Mars", relation=how)] if how else [])


def _great_person(planet: str) -> Callable[[Moment], Result]:
    def find(m: Moment) -> Result:
        strong = "exalted" if _exalted(m, planet) else "own sign" if _own(m, planet) else None
        return Result([_seen(m, planet, dignity=strong)] if strong and m.house(planet) in KENDRA else [])
    return find


def _vipareeta(m: Moment) -> Result:
    names = {6: "Harsha", 8: "Sarala", 12: "Vimala"}
    return Result([_seen(m, m.lord(h), lord_of=h, name=names[h]) for h in TRIKA if m.house(m.lord(h)) in TRIKA])


def _neecha_bhanga(m: Moment) -> Result:
    found = []
    for p in filter(lambda p: _fallen(m, p), PLANETS):
        sign = m.chart.sign(p)
        host, raiser = SIGN_LORDS[sign], SIGN_LORDS[EXALTATION[p]]
        reasons = [f"{who} is in an angle from the {start}" for who in dict.fromkeys((host, raiser)) if who != p
                   for start, point in (("ascendant", "Lagna"), ("Moon", "Moon"))
                   if not (who == "Moon" and point == "Moon") and m.chart.house(who, point) in KENDRA]
        if host != p and (m.aspects(host, p) or m.together(host, p)):
            reasons.append(f"{host}, lord of the sign, joins or aspects {p}")
        if reasons:
            found.append(_seen(m, p, cancelled_because=reasons))
    return Result(found)


def _lakshmi(m: Moment) -> Result:
    ninth, first = m.lord(9), m.lord(1)
    if m.house(ninth) not in KENDRA or not (_own(m, ninth) or _exalted(m, ninth)):
        return Result([])
    weak = _fallen(m, first) or m.chart.is_combust(first) or m.house(first) in TRIKA
    return Result([_seen(m, ninth, first, lords_of=[9, 1])], ("The ascendant lord is weak.",) if weak else ())


def _saraswati(m: Moment) -> Result:
    good = all(m.house(p) in (1, 2, 4, 5, 7, 9, 10) for p in ("Jupiter", "Venus", "Mercury"))
    strong = m.chart.dignity("Jupiter") in ("exalted", "moolatrikona", "own", "friendly")
    return Result([_seen(m, "Jupiter", "Venus", "Mercury")] if good and strong else [])


def _adhi(m: Moment) -> Result:
    places = [_from_moon(m, p) for p in ("Mercury", "Jupiter", "Venus")]
    return Result([_seen(m, "Mercury", "Jupiter", "Venus", from_moon=places)] if set(places) <= {6, 7, 8} else [])


def _amala(m: Moment) -> Result:
    found = []
    for point in ("Lagna", "Moon"):
        there = [p for p in m.chart.longitude if m.chart.house(p, point) == 10]
        if there and set(there) <= m.chart.benefics():
            found.append(_seen(m, *there, tenth_from="ascendant" if point == "Lagna" else "Moon"))
    return Result(found)


def _parivartana(m: Moment) -> Result:
    found = []
    for a, b in combinations(PLANETS, 2):
        if _exchange(m, a, b):
            pair = {m.house(a), m.house(b)}
            kind = "Dainya" if pair & set(TRIKA) else "Khala" if 3 in pair else "Maha"
            found.append(_seen(m, a, b, type=kind))
    return Result(found)


def _beside_moon(m: Moment) -> tuple[list[str], list[str]]:
    return tuple([p for p in _STARS if _from_moon(m, p) == h] for h in (12, 2))


def _lunar(kind: str) -> Callable[[Moment], Result]:
    def find(m: Moment) -> Result:
        before, after = _beside_moon(m)
        chosen = {"anapha": before and not after and before, "sunapha": after and not before and after,
                  "durudhura": before and after and before + after}[kind]
        return Result([_seen(m, *chosen, from_moon=[_from_moon(m, p) for p in chosen])] if chosen else [])
    return find


def _kemadruma(m: Moment) -> Result:
    if any(_beside_moon(m)):
        return Result([])
    blocks = []
    if any(m.together(p, "Moon") for p in _STARS):
        blocks.append("Another planet is with the Moon.")
    if any(m.house(p) in KENDRA for p in _STARS):
        blocks.append("A planet other than the Sun is in an angle from the ascendant.")
    return Result([_seen(m, "Moon", empty_from_moon=[2, 12])], tuple(blocks))


MANGLIK_HOUSES = (1, 2, 4, 7, 8, 12)


def _manglik(m: Moment) -> Result:
    counts = {point: m.chart.house("Mars", point) for point in ("Lagna", "Moon", "Venus")}
    hits = [p for p, h in counts.items() if h in MANGLIK_HOUSES]
    if not hits:
        return Result([])
    blocks = []
    if _own(m, "Mars") or _exalted(m, "Mars"):
        blocks.append("Mars is in its own or exaltation sign.")
    if m.together("Jupiter", "Mars") or m.aspects("Jupiter", "Mars"):
        blocks.append("Jupiter joins or aspects Mars.")
    return Result([_seen(m, "Mars", counted_from=[{"point": p, "house": counts[p]} for p in hits])], tuple(blocks))


def _kala_sarpa(m: Moment) -> Result:
    ahead = [(m.chart.longitude[p] - m.chart.longitude["Rahu"]) % 360 < 180 for p in PLANETS]
    if len(set(ahead)) > 1:
        return Result([])
    return Result([_seen(m, "Rahu", "Ketu", all_planets_between="Rahu and Ketu" if ahead[0] else "Ketu and Rahu")])


def _joined(planets: tuple[str, ...], others: tuple[str, ...]) -> Callable[[Moment], Result]:
    def find(m: Moment) -> Result:
        return Result([_seen(m, p, o, relation="same sign") for p in planets for o in others if m.together(p, o)])
    return find


def _pitru(m: Moment) -> Result:
    found = _joined(("Sun",), NODES)(m).evidence
    return Result(found + [_seen(m, n, relation="in the ninth house") for n in NODES if m.house(n) == 9])


_PARTNER = "Compares two people, so one chart cannot show it. The values it needs are under compatibility."
_PRACTICE = "General practice; a source is not yet cleared"
_BPHS = "Brihat Parashara Hora Shastra"


def _yoga(id_, name, rule, source, find, exceptions="None recorded.", kind="yoga"):
    return Yoga(id_, name, kind, rule, source or _PRACTICE, source is not None, find, exceptions)


def _dosha(id_, name, rule, source, find, exceptions="None recorded."):
    return _yoga(id_, name, rule, source, find, exceptions, "dosha")


_FIVE = "in its own or exaltation sign, in house 1, 4, 7 or 10 from the ascendant."
YOGAS = (
    _yoga("raja", "Raja Yoga", "A lord of an angle and a lord of house 5 or 9 exchange signs, sit together in an "
          "angle or trine, or fully aspect each other.", f"{_BPHS} 34.11-15", _raja,
          "Not counted when every such pair includes a lord of house 6, 8 or 12."),
    _yoga("dhana", "Dhana Yoga", "Lords of houses 1, 2, 5, 9 and 11 join in the same ways.", None, _dhana),
    _yoga("gaja_kesari", "Gaja Kesari Yoga", "Jupiter is in an angle from the ascendant or the Moon, and a benefic "
          "joins or aspects it.", f"{_BPHS} 36.3-4", _gaja_kesari,
          "Jupiter debilitated, combust or in an enemy's sign."),
    _yoga("budha_aditya", "Budha Aditya Yoga", "The Sun and Mercury are in one sign.", None, _budha_aditya),
    _yoga("chandra_mangala", "Chandra Mangala Yoga", "The Moon and Mars are in the same or opposite signs.", None,
          _chandra_mangala),
    *(_yoga(name.lower(), f"{name} Yoga", f"{planet} is {_FIVE}", f"{_BPHS} 75.1-2", _great_person(planet))
      for name, planet in (("Ruchaka", "Mars"), ("Bhadra", "Mercury"), ("Hamsa", "Jupiter"),
                           ("Malavya", "Venus"), ("Shasha", "Saturn"))),
    _yoga("vipareeta_raja", "Vipareeta Raja Yoga", "A lord of house 6, 8 or 12 is in one of those houses.", None,
          _vipareeta),
    _yoga("neecha_bhanga", "Neecha Bhanga Raja Yoga", "A debilitated planet is relieved: the lord of its sign, or of "
          "its exaltation sign, is in an angle from the ascendant or Moon, or the lord of its sign joins or aspects "
          "it.", None, _neecha_bhanga),
    _yoga("dharma_karma_adhipati", "Dharma Karma Adhipati Yoga", "The lords of houses 9 and 10 exchange signs, sit "
          "together in an angle or trine, or fully aspect each other.", f"{_BPHS} 34.11-12", _dharma_karma),
    _yoga("lakshmi", "Lakshmi Yoga", "The lord of house 9 is in an angle in its own or exaltation sign, and the "
          "ascendant lord is strong.", f"{_BPHS} 36.27-28", _lakshmi,
          "The ascendant lord is debilitated, combust or in house 6, 8 or 12."),
    _yoga("saraswati", "Saraswati Yoga", "Jupiter, Venus and Mercury are in angles, trines or house 2, with Jupiter in "
          "its own, exaltation or a friendly sign.", None, _saraswati),
    _yoga("adhi", "Adhi Yoga", "Mercury, Jupiter and Venus are in houses 6, 7 and 8 from the Moon.",
          f"Brihat Jataka 13.2; {_BPHS} 37.5", _adhi),
    _yoga("amala", "Amala Yoga", "Only benefics are in house 10 from the ascendant or the Moon.",
          f"{_BPHS} 36.5-6", _amala),
    _yoga("parivartana", "Parivartana Yoga", "Two planets are in each other's signs.", None, _parivartana),
    _yoga("anapha", "Anapha Yoga", "A planet other than the Sun is in house 12 from the Moon, and none in house 2.",
          f"Brihat Jataka 13.3; {_BPHS} 37.7-10", _lunar("anapha")),
    _yoga("sunapha", "Sunapha Yoga", "A planet other than the Sun is in house 2 from the Moon, and none in house 12.",
          f"Brihat Jataka 13.3; {_BPHS} 37.7-10", _lunar("sunapha")),
    _yoga("durudhura", "Durudhura Yoga", "Planets other than the Sun are in houses 2 and 12 from the Moon.",
          f"Brihat Jataka 13.3; {_BPHS} 37.7-10", _lunar("durudhura")),
    _dosha("kemadruma", "Kemadruma Yoga (Kemadruma Dosha)", "No planet other than the Sun is in house 2 or 12 from the "
           "Moon.", f"Brihat Jataka 13.3; {_BPHS} 37.11-13", _kemadruma,
           "A planet is with the Moon, or one other than the Sun is in an angle from the ascendant."),
    _dosha("manglik", "Manglik Dosha (Kuja Dosha)", "Mars is in house 1, 2, 4, 7, 8 or 12 from the ascendant, the Moon "
           "or Venus. Lists of houses differ.", None, _manglik,
           "Mars in its own or exaltation sign, or joined or aspected by Jupiter."),
    _dosha("kala_sarpa", "Kala Sarpa Dosha", "All seven planets are on one side of the line from Rahu to Ketu. Not "
           "found in the classical texts held here.", None, _kala_sarpa),
    _dosha("pitru", "Pitru Dosha", "The Sun is with Rahu or Ketu, or one of them is in house 9. Definitions differ.",
           None, _pitru),
    _dosha("guru_chandal", "Guru Chandal Yoga", "Jupiter and Rahu are in one sign.", None,
           _joined(("Jupiter",), ("Rahu",))),
    _dosha("grahana", "Grahana Yoga", "The Sun or Moon is in one sign with Rahu or Ketu.", None,
           _joined(("Sun", "Moon"), NODES)),
    _dosha("shrapit", "Shrapit Yoga", "Saturn and Rahu are in one sign.", None, _joined(("Saturn",), ("Rahu",))),
    _dosha("nadi", "Nadi Dosha", _PARTNER, None, None),
    _dosha("bhakoot", "Bhakoot Dosha", _PARTNER, None, None),
    _dosha("gana", "Gana Dosha", _PARTNER, None, None),
)


def find_yogas(m: Moment) -> list[dict[str, Any]]:
    """What this moment shows. The wording of each rule is added once, by describe."""
    rows = []
    for yoga in YOGAS:
        if yoga.find is None:
            rows.append({"name": yoga.id, "status": "needs_partner", "evidence": [], "exceptions_met": []})
            continue
        result = yoga.find(m)
        status = "absent" if not result.evidence else "cancelled" if result.exceptions else "present"
        rows.append({"name": yoga.id, "status": status, "evidence": result.evidence,
                     "exceptions_met": list(result.exceptions)})
    return rows


def describe(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"id": y.id, "name": y.name, "kind": y.kind, "status": row["status"] or "depends_on_birth_time",
             "evidence": row["evidence"], "exceptions_met": row["exceptions_met"], "rule": y.rule,
             "exceptions": y.exceptions, "source": y.source, "source_checked": y.source_checked}
            for y, row in zip(YOGAS, rows)]
