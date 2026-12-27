"""Rebuild tests/fixtures/reference_charts.json with Swiss Ephemeris, which shares no code with Astro.

Usage: pip install pyswisseph==2.10.3.2 && PYTHONPATH=. python scripts/build_reference_charts.py
Swiss Ephemeris is AGPL or paid. Use it only here, never as an app dependency.
"""
import json
from pathlib import Path

import swisseph as swe

from app.domains.astronomy.ephemeris import geocentric_latitude

CASES = [  # UTC date and time, latitude, longitude
    ("1901-03-04T05:06:07", 28.61, 77.21), ("1925-11-30T23:40:00", 51.51, -0.13),
    ("1943-07-14T03:17:00", 22.57, 88.36), ("1956-03-21T00:00:00", 13.08, 80.27),
    ("1969-12-31T12:00:00", -33.87, 151.21), ("1984-02-29T18:29:00", 19.07, 72.88),
    ("1990-01-01T06:30:00", 17.38, 78.46), ("1999-08-11T11:03:00", 48.85, 2.35),
    ("2000-02-29T01:15:00", 40.71, -74.01), ("2008-10-01T14:45:00", -1.29, 36.82),
]
BODIES = {"Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS, "Mercury": swe.MERCURY,
          "Jupiter": swe.JUPITER, "Venus": swe.VENUS, "Saturn": swe.SATURN, "Rahu": swe.MEAN_NODE}
OUT = Path(__file__).resolve().parents[1] / "tests/fixtures/reference_charts.json"


def main() -> None:
    charts = []
    for stamp, latitude, longitude in CASES:
        day, clock = stamp.split("T")
        jd = swe.utc_to_jd(*map(int, day.split("-")), *map(int, clock.split(":")), swe.GREG_CAL)[1]
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        found = {n: round(swe.calc_ut(jd, i, swe.FLG_MOSEPH | swe.FLG_SIDEREAL)[0][0], 6)
                 for n, i in BODIES.items()}
        rising = swe.houses_ex(jd, latitude, longitude, b"W", swe.FLG_SIDEREAL)[1][0]
        swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
        cusps = swe.houses_ex(jd, geocentric_latitude(latitude), longitude, b"P", swe.FLG_SIDEREAL)[0]
        charts.append({"utc": stamp + "+00:00", "latitude": latitude, "longitude": longitude,
                       "ascendant": round(rising, 6), "bodies": found,
                       "kp_cusps": [round(c, 6) for c in cusps]})
    OUT.write_text(json.dumps({"source": f"Swiss Ephemeris {swe.version}, Moshier model, Lahiri, mean node; KP cusps Krishnamurti, Placidus",
                               "charts": charts}, indent=1) + "\n")


if __name__ == "__main__":
    main()
