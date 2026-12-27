"""The almanac at birth. Conventions are named in settings and explained in architecture/VEDIC-PROFILE.md."""
from datetime import timedelta
from typing import Any
from zoneinfo import ZoneInfo

from app.domains.astronomy.chart import sign_of
from app.domains.profile.moment import SYNODIC_MONTH, Moment
from app.domains.profile.tables import KARANAS, MONTHS, RITUS, SAMVATSARAS, TITHIS, WEEKDAYS, YOGAS


def weekday(m: Moment) -> int | None:
    """From Sunday as 0. The day changes at sunrise, not midnight."""
    return None if m.day is None else m.day.date.isoweekday() % 7


def karana_of(elongation: float) -> str:
    half = int(elongation // 6) % 60
    fixed = {0: "Kimstughna", 57: "Shakuni", 58: "Chatushpada", 59: "Naga"}
    return fixed.get(half) or KARANAS[(half - 1) % 7]


def tithi_of(elongation: float) -> tuple[int, str]:
    """1 to 30 through the lunar month, and its name."""
    number = int(elongation // 12) % 30 + 1
    if number % 15:
        return number, TITHIS[(number - 1) % 15]
    return number, "Purnima" if number == 15 else "Amavasya"


def lunar_month(m: Moment) -> dict[str, Any]:
    """The month is named from the Sun's sign when it begins. With no change of sign it is an extra month."""
    month = (sign_of(m.month.sun_at_start) + 1) % 12
    extra = sign_of(m.month.sun_at_start) == sign_of(m.month.sun_at_end)
    waning = m.elongation >= 180
    # Every Chaitra begins in March or April, so an estimate a month out still finds the right year.
    began = m.month.start - timedelta(days=month * SYNODIC_MONTH)
    shaka = began.year - 78
    ritu = RITUS[month // 2]
    return {
        "amanta": MONTHS[month],
        "purnimanta": MONTHS[(month + 1) % 12 if waning and not extra else month],
        "extra_month": extra,
        "shaka_year": shaka, "vikrama_year": shaka + 135,
        "samvatsara": SAMVATSARAS[(shaka + 11) % 60],
        "ritu": ritu[0], "ritu_english": ritu[1],
    }


def panchanga(m: Moment, zone: ZoneInfo) -> dict[str, Any]:
    number, name = tithi_of(m.elongation)
    sun, moon = m.chart.longitude["Sun"], m.chart.longitude["Moon"]
    day = weekday(m)
    vara = WEEKDAYS[day] if day is not None else (None, None, None)

    def clock(moment):
        return moment and moment.astimezone(zone).isoformat(timespec="seconds")

    return {
        "tithi": name, "tithi_number": (number - 1) % 15 + 1,
        "paksha": "Shukla" if number <= 15 else "Krishna",
        "nitya_yoga": YOGAS[int((sun + moon) % 360 * 27 // 360) % 27],
        "karana": karana_of(m.elongation),
        "vara": vara[1], "vara_english": vara[0], "vara_lord": vara[2],
        "sunrise": clock(m.day and m.day.sunrise), "sunset": clock(m.day and m.day.sunset),
        "born_by": None if m.day is None else "Day" if m.born_by_day else "Night",
        "lunar_month": lunar_month(m),
        # The northern course runs while the sidereal Sun goes from Capricorn to Gemini.
        "ayana": "Uttarayana" if sign_of(sun) in (9, 10, 11, 0, 1, 2) else "Dakshinayana",
    }
