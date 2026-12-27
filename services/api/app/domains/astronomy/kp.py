"""KP chart facts: star, sub and sub-sub lords, and the houses each planet signifies.

Method: K. Subramaniam, Astrology for Beginners, volume 4, PDF pages 668 to 690.
Pure functions, no input or output.
"""
from dataclasses import dataclass
from functools import cached_property

from app.domains.astronomy.chart import SIGN_LORDS, sign_of
from app.domains.astronomy.ephemeris import Sky
from app.domains.astronomy.vimshottari import CYCLE_YEARS, ORDER

NODES = ("Rahu", "Ketu")
_STAR_ARCSECONDS = 48000  # 13°20'


@dataclass(frozen=True)
class Lords:
    sign: str
    star: str
    sub: str
    sub_sub: str


def _divide(first: int, years: float) -> tuple[int, float]:
    """Split a span in the Vimśottarī proportion. Returns the lord's index and the part of 120 left."""
    for step in range(9):
        index = (first + step) % 9
        length = ORDER[index][1]
        if years < length:
            return index, years / length * CYCLE_YEARS
        years -= length
    raise ValueError("Outside the span.")


def lords_of(longitude: float) -> Lords:
    star, inside = divmod(longitude * 3600, _STAR_ARCSECONDS)
    first = int(star) % 9
    sub, rest = _divide(first, inside * CYCLE_YEARS / _STAR_ARCSECONDS)
    sub_sub, _ = _divide(sub, rest)
    return Lords(SIGN_LORDS[sign_of(longitude)], ORDER[first][0], ORDER[sub][0], ORDER[sub_sub][0])


@dataclass(frozen=True)
class KpChart:
    longitude: dict[str, float]
    speed: dict[str, float]
    cusps: tuple[float, ...]

    @cached_property
    def planet_lords(self) -> dict[str, Lords]:
        return {p: lords_of(x) for p, x in self.longitude.items()}

    @cached_property
    def cusp_lords(self) -> dict[int, Lords]:
        return {house: lords_of(x) for house, x in enumerate(self.cusps, 1)}

    def _house_at(self, planet: str) -> int:
        x = self.longitude[planet]
        for house in range(1, 13):
            start, end = self.cusps[house - 1], self.cusps[house % 12]
            if (x - start) % 360 < (end - start) % 360:
                # Page 686: a planet just short of a cusp, in the same star and sub, counts as on it.
                following = house % 12 + 1
                here, there = lords_of(x), lords_of(end)
                near = (end - x) % 360 < _STAR_ARCSECONDS / 3600
                same = (here.star, here.sub) == (there.star, there.sub)
                return following if near and same else house
        raise ValueError("Cusps do not cover the zodiac.")

    @cached_property
    def occupied(self) -> dict[str, int]:
        return {p: self._house_at(p) for p in self.longitude}

    @cached_property
    def _star_lords_in_use(self) -> frozenset[str]:
        return frozenset(l.star for l in self.planet_lords.values())

    def _owned(self, planet: str) -> set[int]:
        """Houses owned through the sign on the cusp. A tenant takes the house from its owner."""
        tenanted = set(self.occupied.values())
        return {h for h, l in self.cusp_lords.items() if l.sign == planet and h not in tenanted}

    def _results(self, planet: str) -> set[int]:
        """What a planet has to offer: the house it is in and the empty houses it owns.

        A node owns nothing and acts for the lord of its sign.
        """
        houses = {self.occupied[planet]}
        if planet not in NODES:
            return houses | self._owned(planet)
        lord = self.planet_lords[planet].sign
        houses.add(self.occupied[lord])
        return houses if lord in self._star_lords_in_use else houses | self._owned(lord)

    @cached_property
    def star_level(self) -> dict[str, frozenset[int]]:
        """Houses signified through the star lord, plus the planet's own if nobody is in its stars."""
        replaced = {self.planet_lords[n].sign for n in NODES}
        found = {}
        for planet, lords in self.planet_lords.items():
            houses = self._results(lords.star)
            if planet not in self._star_lords_in_use and planet not in replaced:
                houses |= self._results(planet)
            found[planet] = frozenset(houses)
        return found

    @cached_property
    def sub_level(self) -> dict[str, frozenset[int]]:
        """Houses signified through the sub lord, or through its star lord if its stars are occupied."""
        found = {}
        for planet, lords in self.planet_lords.items():
            decider = lords.sub
            if decider in self._star_lords_in_use:
                decider = self.planet_lords[decider].star
            found[planet] = frozenset(self._results(decider))
        return found

    def moves_forward(self, planet: str) -> bool:
        """False for a retrograde planet, or one in the star of a retrograde planet.

        The nodes always move backwards, so the test is not applied to them.
        """
        return all(p in NODES or self.speed[p] >= 0 for p in (planet, self.planet_lords[planet].star))


def kp_charts_from(sky: Sky) -> list[KpChart]:
    return [KpChart({k: float(v[i]) for k, v in sky.longitude.items()},
                    {k: float(v[i]) for k, v in sky.speed.items()},
                    tuple(float(c) for c in sky.cusps[:, i]))
            for i in range(sky.cusps.shape[1])]
