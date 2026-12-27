"""Cast KP charts for a birth, and list what is settled across the possible birth times."""
from dataclasses import asdict
from datetime import timedelta
from typing import Any

from app.domains.astronomy.birth import BirthInput
from app.domains.astronomy.birth_time import BirthWindow, birth_window
from app.domains.astronomy.ephemeris import geocentric_latitude, krishnamurti_ayanamsha, sky_at
from app.domains.astronomy.kp import KpChart, kp_charts_from
from app.domains.astronomy.vimshottari import YEAR_DAYS

# Every choice that changes a result. Draft values, pending approval by a reviewer.
SETTINGS = {"zodiac": "sidereal", "ayanamsha": "krishnamurti", "houses": "placidus",
            "cusp_latitude": "geocentric", "nodes": "mean",
            "vimshottari_year_days": YEAR_DAYS}
# The sub lord of a cusp can change within three minutes, so test an uncertain time every minute.
_STEP = timedelta(minutes=1)


def cast(birth: BirthInput) -> tuple[BirthWindow, list[KpChart]]:
    """KP charts across the possible birth moments. Needs a birth time."""
    window = birth_window(birth.birth_date, birth.local_birth_time, birth.iana_timezone,
                          birth.dst_fold, birth.margin_minutes, _STEP)
    return window, kp_charts_from(sky_at(window.samples, geocentric_latitude(birth.latitude),
                                         birth.longitude, krishnamurti_ayanamsha))


def chart_details(window: BirthWindow, charts: list[KpChart]) -> dict[str, Any]:
    exact = charts[window.samples.index(window.stated)]

    def lords(pick) -> dict[str, str | None]:
        options = [asdict(pick(c)) for c in charts]
        return {f"{k}_lord": _same(o[k] for o in options) for k in options[0]}

    def houses(pick) -> list[int] | None:
        agreed = _same(pick(c) for c in charts)
        return None if agreed is None else sorted(agreed)

    return {
        "cusps": [{"house": h, "longitude": round(exact.cusps[h - 1], 4),
                   **lords(lambda c: c.cusp_lords[h])} for h in range(1, 13)],
        "planets": [{"name": p, "longitude": round(exact.longitude[p], 4),
                     "house": _same(c.occupied[p] for c in charts),
                     **lords(lambda c: c.planet_lords[p]),
                     "signifies_by_star": houses(lambda c: c.star_level[p]),
                     "signifies_by_sub": houses(lambda c: c.sub_level[p])} for p in exact.longitude],
    }


def _same(values) -> Any | None:
    """The value, if every possible chart agrees on it."""
    found = set(values)
    return found.pop() if len(found) == 1 else None
