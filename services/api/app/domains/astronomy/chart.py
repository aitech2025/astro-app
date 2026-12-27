"""Chart facts derived from sidereal longitudes. Pure functions, no input or output."""
from dataclasses import dataclass

from app.domains.astronomy.ephemeris import PLANETS, Sky

SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
SIGN_LORDS = ("Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
              "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter")
NAKSHATRAS = (
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya",
    "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati",
    "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana",
    "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati")

# Brihat Jataka I.13 and I.14.
EXALTATION = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
MOOLATRIKONA = {"Sun": 4, "Moon": 1, "Mars": 0, "Mercury": 5, "Jupiter": 8, "Venus": 6, "Saturn": 10}
# Brihat Jataka II.16 and II.17: natural friends and enemies; anyone else is neutral.
FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"}, "Moon": {"Sun", "Mercury"}, "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"}, "Jupiter": {"Sun", "Moon", "Mars"}, "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Venus", "Mercury"}}
ENEMIES = {
    "Sun": {"Saturn", "Venus"}, "Moon": set(), "Mars": {"Mercury"}, "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"}, "Venus": {"Sun", "Moon"}, "Saturn": {"Sun", "Moon", "Mars"}}
# Brihat Jataka VII.2, note (f): degrees from the Sun, (direct, retrograde).
# The scan loses Venus's retrograde figure. 8 is the usual value and needs checking against a print.
COMBUSTION = {"Moon": (12, 12), "Mars": (17, 17), "Mercury": (14, 12), "Jupiter": (11, 11),
              "Venus": (10, 8), "Saturn": (15, 15)}


def sign_of(longitude: float) -> int:
    return int(longitude // 30) % 12


def navamsa_of(longitude: float) -> int:
    """Nine parts per sign, counted on from Aries through the zodiac (Brihat Jataka I.6)."""
    return int(longitude * 3 // 10) % 12


def nakshatra_of(longitude: float) -> tuple[int, int]:
    quarter = int(longitude * 3 // 10) % 108
    return quarter // 4, quarter % 4 + 1


def house_from(reference_sign: int, sign: int) -> int:
    return (sign - reference_sign) % 12 + 1


@dataclass(frozen=True)
class Chart:
    longitude: dict[str, float]
    speed: dict[str, float]
    ascendant: float

    def sign(self, body: str) -> int:
        return sign_of(self.ascendant if body == "Lagna" else self.longitude[body])

    def house(self, planet: str, reference: str) -> int:
        return house_from(self.sign(reference), self.sign(planet))

    def lord_of_house(self, house: int, reference: str) -> str:
        return SIGN_LORDS[(self.sign(reference) + house - 1) % 12]

    def navamsa_lord(self, planet: str) -> str:
        return SIGN_LORDS[navamsa_of(self.longitude[planet])]

    def is_combust(self, planet: str) -> bool:
        if planet not in COMBUSTION:
            return False
        gap = abs((self.longitude[planet] - self.longitude["Sun"] + 180) % 360 - 180)
        return gap < COMBUSTION[planet][self.speed[planet] < 0]

    def dignity(self, planet: str) -> str:
        """Order matters: the Moon and Mercury have two of these states in one sign."""
        sign = self.sign(planet)
        lord = SIGN_LORDS[sign]
        if sign == EXALTATION[planet]:
            return "exalted"
        if sign == (EXALTATION[planet] + 6) % 12:
            return "debilitated"
        if sign == MOOLATRIKONA[planet]:
            return "moolatrikona"
        if lord == planet:
            return "own"
        if lord in FRIENDS[planet]:
            return "friendly"
        return "inimical" if lord in ENEMIES[planet] else "neutral"

    def malefics(self) -> frozenset[str]:
        """Brihat Jataka II.5: Sun, Mars, Saturn, a waning Moon, and Mercury joined with any of them."""
        found = {"Sun", "Mars", "Saturn"}
        if (self.longitude["Moon"] - self.longitude["Sun"]) % 360 >= 180:
            found.add("Moon")
        if any(self.sign(p) == self.sign("Mercury") for p in found):
            found.add("Mercury")
        return frozenset(found)

    def benefics(self) -> frozenset[str]:
        return frozenset(PLANETS) - self.malefics()


def charts_from(sky: Sky) -> list[Chart]:
    return [Chart({k: float(v[i]) for k, v in sky.longitude.items()},
                  {k: float(v[i]) for k, v in sky.speed.items()}, float(sky.ascendant[i]))
            for i in range(len(sky.ascendant))]
