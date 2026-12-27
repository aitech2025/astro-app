"""The sixteen divisional charts (Parashara, chapter 6). Always worked from full longitudes."""
from typing import Any

from app.domains.astronomy.chart import SIGNS, Chart, house_from

CHARTS = (
    (1, "Rashi", "Main birth horoscope"), (2, "Hora", "Wealth"), (3, "Drekkana", "Siblings and initiative"),
    (4, "Chaturthamsha", "Property and fortune"), (7, "Saptamsa", "Children and progeny"),
    (9, "Navamsa", "Dharma, marriage and planetary strength"), (10, "Dasamsa", "Career and profession"),
    (12, "Dwadashamsa", "Parents and ancestry"), (16, "Shodashamsa", "Comforts and conveyances"),
    (20, "Vimshamsa", "Spiritual practice"), (24, "Chaturvimshamsa", "Education and learning"),
    (27, "Saptavimshamsa", "Strengths and weaknesses"), (30, "Trimsamsa", "Difficulties"),
    (40, "Khavedamsa", "Auspicious and inauspicious influences"), (45, "Akshavedamsa", "General character"),
    (60, "Shashtiamsa", "Fine detail of all matters"))
VERSION = "parashara-1"

# Upper limit in degrees and the sign, for odd signs then even signs.
_TRIMSAMSA = (((5, 0), (10, 10), (18, 8), (25, 2), (30, 6)), ((5, 1), (12, 5), (20, 11), (25, 9), (30, 7)))
# First sign counted from, by movable, fixed or dual.
_BY_MODALITY = {16: (0, 4, 8), 20: (0, 8, 4), 45: (0, 4, 8)}


def varga_of(longitude: float, number: int) -> tuple[int, float]:
    """The sign in this chart, and how far through it, in degrees."""
    sign, inside = int(longitude // 30) % 12, longitude % 30
    even = sign % 2
    if number == 30:
        low = 0
        for high, target in _TRIMSAMSA[even]:
            if inside < high:
                return target, (inside - low) / (high - low) * 30
            low = high
    part, rest = divmod(inside * number / 30, 1)
    part = min(int(part), number - 1)
    if number == 2:
        target = 4 if part == even else 3
    elif number in (3, 4):
        target = sign + part * 12 // number
    elif number in _BY_MODALITY:
        target = _BY_MODALITY[number][sign % 3] + part
    else:
        first = {1: sign, 7: sign + 6 * even, 9: sign * 9, 10: sign + 8 * even, 12: sign, 24: 4 - even,
                 27: sign % 4 * 3, 40: 6 * even, 60: sign}[number]
        target = first + part
    return target % 12, rest * 30


def divisional_charts(chart: Chart) -> list[dict[str, Any]]:
    charts = []
    for number, name, topic in CHARTS:
        rising, degree = varga_of(chart.ascendant, number)
        placed = {p: varga_of(x, number) for p, x in chart.longitude.items()}
        charts.append({
            "chart": f"D{number}", "name": name, "association": topic,
            "ascendant": {"sign": SIGNS[rising], "degree": degree},
            "planets": [{"name": p, "sign": SIGNS[sign], "degree": inside, "house": house_from(rising, sign)}
                        for p, (sign, inside) in placed.items()]})
    return charts


def is_pushkara(longitude: float) -> bool:
    """Two set navamsas in each sign, by element."""
    part = int(longitude % 30 * 3 // 10) + 1
    return part in ((7, 9), (3, 5), (6, 8), (1, 3))[int(longitude // 30) % 4]
