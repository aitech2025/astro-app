"""Planet longitudes from NASA JPL's DE421, read with Skyfield (MIT licence).

Everything is geocentric, apparent, and measured on the true ecliptic of date.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from importlib.metadata import version
from importlib.resources import files

import numpy as np
from skyfield import nutationlib
from skyfield.api import load, load_file

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
_TARGETS = {"Sun": "sun", "Moon": "moon", "Mars": "mars", "Mercury": "mercury",
            "Jupiter": "jupiter barycenter", "Venus": "venus", "Saturn": "saturn barycenter"}
# DE421 starts in July 1899 and ends in October 2053.
SUPPORTED_YEARS = (1900, 2052)

# Lahiri (Indian Calendar Reform Committee): 23°15'00.658" on 21 March 1956, including nutation then.
_LAHIRI_EPOCH_JD = 2435553.5
_LAHIRI_MEAN_AT_EPOCH = 23.250182778 - 0.004658035


class UnsupportedDate(ValueError):
    pass


@dataclass(frozen=True)
class Sky:
    """Sidereal longitudes in degrees. Every array has one entry per requested instant."""

    longitude: dict[str, np.ndarray]
    speed: dict[str, np.ndarray]
    ascendant: np.ndarray
    ayanamsha: np.ndarray


def ephemeris_version() -> str:
    return f"DE421 (skyfield-data {version('skyfield-data')}, skyfield {version('skyfield')})"


@lru_cache(maxsize=1)
def _kernel():
    return load_file(str(files("skyfield_data") / "data" / "de421.bsp"))


@lru_cache(maxsize=1)
def _timescale():
    return load.timescale(builtin=True)


def _times(instants):
    """Civil clocks followed the Earth's rotation (UT1) until leap seconds began in 1972."""
    scale = _timescale()
    tt = []
    for instant in instants:
        if instant.year >= 1972:
            tt.append(scale.from_datetime(instant).tt)
        else:
            tt.append(scale.ut1_jd(2440587.5 + instant.timestamp() / 86400).tt)
    return scale.tt_jd(np.array(tt))


def _precession(jd_tt):
    """IAU 2006 general precession in longitude since J2000, in degrees."""
    t = (jd_tt - 2451545.0) / 36525.0
    return (5028.796195 * t + 1.1054348 * t**2) / 3600.0


def lahiri_ayanamsha(jd_tt):
    return _LAHIRI_MEAN_AT_EPOCH + _precession(jd_tt) - _precession(_LAHIRI_EPOCH_JD)


def _mean_node(jd_tt):
    t = (jd_tt - 2451545.0) / 36525.0
    return 125.0445479 - 1934.1362891 * t + 0.0020754 * t**2 + t**3 / 467441


def sky_at(instants: tuple[datetime, ...], latitude: float, longitude: float) -> Sky:
    first, last = SUPPORTED_YEARS
    instants = tuple(i.astimezone(timezone.utc) for i in instants)
    if any(not first <= i.year <= last for i in instants):
        raise UnsupportedDate(f"Dates from {first} to {last} are supported.")
    t = _times(instants)
    earth = _kernel()["earth"]
    dpsi, deps = nutationlib.iau2000a_radians(t)
    ayanamsha = lahiri_ayanamsha(t.tt)
    offset = ayanamsha + np.degrees(dpsi)

    def tropical(name, when):
        _, lon, _ = earth.at(when).observe(_kernel()[_TARGETS[name]]).apparent().ecliptic_latlon("date")
        return lon.degrees

    longitudes, speeds = {}, {}
    before, after = _timescale().tt_jd(t.tt - 0.05), _timescale().tt_jd(t.tt + 0.05)
    for name in PLANETS:
        longitudes[name] = (tropical(name, t) - offset) % 360
        change = tropical(name, after) - tropical(name, before)
        speeds[name] = ((change + 180) % 360 - 180) / 0.1
    # The mean node is already free of nutation.
    longitudes["Rahu"] = (_mean_node(t.tt) - ayanamsha) % 360
    longitudes["Ketu"] = (longitudes["Rahu"] + 180) % 360
    speeds["Rahu"] = speeds["Ketu"] = np.full(len(instants), -1934.1362891 / 36525)

    obliquity = np.radians(nutationlib.mean_obliquity(t.tdb) / 3600.0) + deps
    ramc = np.radians((t.gast * 15 + longitude) % 360)
    phi = np.radians(latitude)
    ascendant = np.degrees(np.arctan2(
        np.cos(ramc), -(np.sin(ramc) * np.cos(obliquity) + np.tan(phi) * np.sin(obliquity))))
    return Sky(longitudes, speeds, (ascendant - offset) % 360, ayanamsha)
