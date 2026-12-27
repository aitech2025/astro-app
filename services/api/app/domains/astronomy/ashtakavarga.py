"""How each planet's present sign relates to the birth chart (Brihat Jataka IX)."""
from app.domains.astronomy.chart import Chart, house_from

# Benefic houses for the moving planet, counted from each birth position (Brihat Jataka IX.1 to 7).
BENEFIC_PLACES = {
    "Sun": {"Sun": (1, 2, 4, 7, 8, 9, 10, 11), "Mars": (1, 2, 4, 7, 8, 9, 10, 11),
            "Saturn": (1, 2, 4, 7, 8, 9, 10, 11), "Venus": (6, 7, 12), "Jupiter": (5, 6, 9, 11),
            "Moon": (3, 6, 10, 11), "Mercury": (3, 5, 6, 9, 10, 11, 12), "Lagna": (3, 4, 6, 10, 11, 12)},
    "Moon": {"Lagna": (3, 6, 10, 11), "Mars": (2, 3, 5, 6, 9, 10, 11), "Moon": (1, 3, 6, 7, 10, 11),
             "Sun": (3, 6, 7, 8, 10, 11), "Saturn": (3, 5, 6, 11), "Mercury": (1, 3, 4, 5, 7, 8, 10, 11),
             "Jupiter": (1, 4, 7, 8, 10, 11, 12), "Venus": (3, 4, 5, 7, 9, 10, 11)},
    "Mars": {"Sun": (3, 5, 6, 10, 11), "Lagna": (1, 3, 6, 10, 11), "Moon": (3, 6, 11),
             "Mars": (1, 2, 4, 7, 8, 10, 11), "Saturn": (1, 4, 7, 8, 9, 10, 11), "Mercury": (3, 5, 6, 11),
             "Venus": (6, 8, 11, 12), "Jupiter": (6, 10, 11, 12)},
    "Mercury": {"Venus": (1, 2, 3, 4, 5, 8, 9, 11), "Saturn": (1, 2, 4, 7, 8, 9, 10, 11),
                "Mars": (1, 2, 4, 7, 8, 9, 10, 11), "Jupiter": (6, 8, 11, 12), "Sun": (5, 6, 9, 11, 12),
                "Mercury": (1, 3, 5, 6, 9, 10, 11, 12), "Moon": (2, 4, 6, 8, 10, 11),
                "Lagna": (1, 2, 4, 6, 8, 10, 11)},
    "Jupiter": {"Mars": (1, 2, 4, 7, 8, 10, 11), "Jupiter": (1, 2, 3, 4, 7, 8, 10, 11),
                "Sun": (1, 2, 3, 4, 7, 8, 9, 10, 11), "Venus": (2, 5, 6, 9, 10, 11), "Moon": (2, 5, 7, 9, 11),
                "Saturn": (3, 5, 6, 12), "Mercury": (1, 2, 4, 5, 6, 9, 10, 11),
                "Lagna": (1, 2, 4, 5, 6, 7, 9, 10, 11)},
    "Venus": {"Lagna": (1, 2, 3, 4, 5, 8, 9, 11), "Moon": (1, 2, 3, 4, 5, 8, 9, 11, 12),
              "Venus": (1, 2, 3, 4, 5, 8, 9, 10, 11), "Saturn": (3, 4, 5, 8, 9, 10, 11), "Sun": (8, 11, 12),
              "Jupiter": (5, 8, 9, 10, 11), "Mercury": (3, 5, 6, 9, 11), "Mars": (3, 5, 6, 9, 11, 12)},
    "Saturn": {"Saturn": (3, 5, 6, 11), "Mars": (3, 5, 6, 10, 11, 12), "Sun": (1, 2, 4, 7, 8, 10, 11),
               "Lagna": (1, 3, 4, 6, 10, 11), "Mercury": (6, 8, 9, 10, 11, 12), "Moon": (3, 6, 11),
               "Venus": (6, 11, 12), "Jupiter": (5, 6, 11, 12)},
}
_UPACHAYA = (3, 6, 10, 11)
_STRONG = ("exalted", "moolatrikona", "own", "friendly")
_WEAK = ("debilitated", "inimical")


def benefic_points(birth: Chart, planet: str, sign: int) -> int:
    """How many of the eight birth positions favour this planet in this sign."""
    return sum(house_from(birth.sign(place), sign) in houses
               for place, houses in BENEFIC_PLACES[planet].items())


def effect(birth: Chart, now: Chart, planet: str) -> tuple[int, str, bool]:
    """Points out of eight, the direction, and whether the source expects it in full (IX.8)."""
    sign = now.sign(planet)
    points = benefic_points(birth, planet, sign)
    growing = house_from(birth.sign("Lagna"), sign) in _UPACHAYA
    dignity = now.dignity(planet)
    if points > 4:
        return points, "favourable", growing or dignity in _STRONG
    if points < 4:
        return points, "cautionary", not growing or dignity in _WEAK
    return points, "balanced", False
