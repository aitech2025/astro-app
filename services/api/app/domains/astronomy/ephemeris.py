"""Planet longitudes from NASA JPL's DE421, read with Skyfield (MIT licence).

Everything is geocentric, apparent, and measured on the true ecliptic of date.
"""
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from importlib.metadata import version
from importlib.resources import files

import numpy as np
from skyfield import almanac, nutationlib
from skyfield.api import load, load_file, wgs84

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
_TARGETS = {"Sun": "sun", "Moon": "moon", "Mars": "mars", "Mercury": "mercury",
            "Jupiter": "jupiter barycenter", "Venus": "venus", "Saturn": "saturn barycenter"}
# Not part of classical astrology. Shown apart, and used by no rule.
OUTER_PLANETS = ("Uranus", "Neptune", "Pluto")
_TARGETS |= {name: f"{name.lower()} barycenter" for name in OUTER_PLANETS}
# DE421 starts in July 1899 and ends in October 2053.
SUPPORTED_YEARS = (1900, 2052)

# Lahiri (Indian Calendar Reform Committee): 23°15'00.658" on 21 March 1956, including nutation then.
_LAHIRI_EPOCH_JD = 2435553.5
_LAHIRI_MEAN_AT_EPOCH = 23.250182778 - 0.004658035
# Krishnamurti: 22°21'50" at the start of 1900.
_KRISHNAMURTI_EPOCH_JD = 2415020.0
_KRISHNAMURTI_AT_EPOCH = 22.363889


class UnsupportedDate(ValueError):
    pass


@dataclass(frozen=True)
class Sky:
    """Sidereal longitudes in degrees. Every array has one entry per requested instant."""

    longitude: dict[str, np.ndarray]
    speed: dict[str, np.ndarray]
    ascendant: np.ndarray
    ayanamsha: np.ndarray
    # Placidus house cusps, shape (12, instants). The first equals the ascendant.
    cusps: np.ndarray
    # Ecliptic latitude in degrees. The lunar nodes are always at 0.
    latitude: dict[str, np.ndarray]
    # True obliquity of the ecliptic in degrees.
    obliquity: np.ndarray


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


def krishnamurti_ayanamsha(jd_tt):
    return _KRISHNAMURTI_AT_EPOCH + _precession(jd_tt) - _precession(_KRISHNAMURTI_EPOCH_JD)


def geocentric_latitude(latitude: float) -> float:
    """The angle seen from the Earth's centre (WGS 84). The KP source casts cusps from it."""
    return float(np.degrees(np.arctan((1 - 1 / 298.257223563) ** 2 * np.tan(np.radians(latitude)))))


def _mean_node(jd_tt):
    t = (jd_tt - 2451545.0) / 36525.0
    return 125.0445479 - 1934.1362891 * t + 0.0020754 * t**2 + t**3 / 467441


def _ecliptic(right_ascension, obliquity):
    """Longitude of the ecliptic point with this right ascension. Radians in, degrees out."""
    return np.degrees(np.arctan2(np.sin(right_ascension), np.cos(right_ascension) * np.cos(obliquity)))


def _placidus(ramc, obliquity, phi, ascendant):
    """Tropical cusps 1 to 12. Cusps 11, 12, 2 and 3 divide the semi-arcs in three, by iteration."""
    def between(third, above):
        side = 1 if above else -1
        start = ramc if above else ramc + np.pi
        ra = start + side * third * np.pi / 6
        for _ in range(500):
            declination = np.arctan(np.tan(obliquity) * np.sin(ra))
            semi_arc = np.pi / 2 + side * np.arcsin(np.tan(phi) * np.tan(declination))
            previous, ra = ra, start + side * third * semi_arc / 3
            if np.max(np.abs(ra - previous)) < 1e-11:
                return _ecliptic(ra, obliquity)
        raise ArithmeticError("House cusps did not settle.")

    upper = {10: _ecliptic(ramc, obliquity), 11: between(1, True), 12: between(2, True),
             1: ascendant, 2: between(2, False), 3: between(1, False)}
    opposite = {(house + 5) % 12 + 1: cusp + 180 for house, cusp in upper.items()}
    return np.array([(upper | opposite)[house] for house in range(1, 13)])


def _tropical(name, when):
    """Apparent ecliptic latitude and longitude of date, in degrees."""
    seen = _kernel()["earth"].at(when).observe(_kernel()[_TARGETS[name]]).apparent()
    latitude, longitude, _ = seen.ecliptic_latlon("date")
    return latitude.degrees, longitude.degrees


def check_year(year: int) -> None:
    first, last = SUPPORTED_YEARS
    if not first <= year <= last:
        raise UnsupportedDate(f"Dates from {first} to {last} are supported.")


def sky_at(instants: tuple[datetime, ...], latitude: float, longitude: float,
           ayanamsha_at: Callable = lahiri_ayanamsha) -> Sky:
    instants = tuple(i.astimezone(timezone.utc) for i in instants)
    for instant in instants:
        check_year(instant.year)
    t = _times(instants)
    dpsi, deps = nutationlib.iau2000a_radians(t)
    ayanamsha = ayanamsha_at(t.tt)
    offset = ayanamsha + np.degrees(dpsi)

    longitudes, speeds, latitudes = {}, {}, {}
    before, after = _timescale().tt_jd(t.tt - 0.05), _timescale().tt_jd(t.tt + 0.05)
    for name in PLANETS:
        latitudes[name], at = _tropical(name, t)
        longitudes[name] = (at - offset) % 360
        change = _tropical(name, after)[1] - _tropical(name, before)[1]
        speeds[name] = ((change + 180) % 360 - 180) / 0.1
    # The mean node is already free of nutation.
    longitudes["Rahu"] = (_mean_node(t.tt) - ayanamsha) % 360
    longitudes["Ketu"] = (longitudes["Rahu"] + 180) % 360
    latitudes["Rahu"] = latitudes["Ketu"] = np.zeros(len(instants))
    speeds["Rahu"] = speeds["Ketu"] = np.full(len(instants), -1934.1362891 / 36525)

    obliquity = np.radians(nutationlib.mean_obliquity(t.tdb) / 3600.0) + deps
    ramc = np.radians((t.gast * 15 + longitude) % 360)
    phi = np.radians(latitude)
    ascendant = np.degrees(np.arctan2(
        np.cos(ramc), -(np.sin(ramc) * np.cos(obliquity) + np.tan(phi) * np.sin(obliquity))))
    cusps = _placidus(ramc, obliquity, phi, ascendant)
    return Sky(longitudes, speeds, (ascendant - offset) % 360, ayanamsha, (cusps - offset) % 360,
               latitudes, np.degrees(obliquity))


def _sidereal(name: str, t) -> np.ndarray:
    dpsi, _ = nutationlib.iau2000a_radians(t)
    return (_tropical(name, t)[1] - lahiri_ayanamsha(t.tt) - np.degrees(dpsi)) % 360


def outer_planets_at(instants: tuple[datetime, ...]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Sidereal longitude and daily speed of Uranus, Neptune and Pluto."""
    t = _times(tuple(i.astimezone(timezone.utc) for i in instants))
    before, after = _timescale().tt_jd(t.tt - 0.05), _timescale().tt_jd(t.tt + 0.05)
    return {name: (_sidereal(name, t),
                   ((_tropical(name, after)[1] - _tropical(name, before)[1] + 180) % 360 - 180) / 0.1)
            for name in OUTER_PLANETS}


def sun_reaches(longitude: float, near: datetime) -> datetime:
    """When the Sun is at this sidereal longitude, close to a moment within a few days of it."""
    moment = near.astimezone(timezone.utc)
    for _ in range(20):
        gap = float((_sidereal("Sun", _times((moment,)))[0] - longitude + 180) % 360 - 180)
        if abs(gap) < 1e-7:
            return moment
        moment -= timedelta(days=gap / 0.98565)
    raise ArithmeticError("The Sun's return did not settle.")


@lru_cache(maxsize=1)
def saturn_signs() -> tuple[tuple[datetime, int], ...]:
    """Every time Saturn enters a sign in the supported years, with the sign number, oldest first.

    The first entry is the start of the supported years, when it was already in that sign.
    """
    first, last = (datetime(year, 1, 1, tzinfo=timezone.utc) for year in (SUPPORTED_YEARS[0], SUPPORTED_YEARS[1] + 1))

    def longitudes(offsets):
        return _sidereal("Saturn", _timescale().tt_jd(_times((first,)).tt[0] + offsets))

    def signs(offsets):
        return (longitudes(offsets) // 30).astype(int) % 12

    # Saturn moves less than 0.14 degrees a day, so only look closely when a sign's edge is within reach.
    coarse = np.append(np.arange(0, (last - first).days, 16.0), (last - first).days)
    inside = longitudes(coarse) % 30
    near = np.minimum(inside, 30 - inside) < 16 * 0.14
    close = np.flatnonzero(near[:-1] | near[1:])
    days = np.unique(np.concatenate([coarse, *(np.arange(coarse[i], coarse[i + 1], 2.0) for i in close)]))
    found = signs(days)
    changes = np.flatnonzero(found[1:] != found[:-1])
    low, high, before = days[changes], days[changes + 1], found[changes]
    for _ in range(20):
        middle = (low + high) / 2
        passed = signs(middle) != before
        low, high = np.where(passed, low, middle), np.where(passed, middle, high)
    return ((first, int(found[0])),
            *((first + timedelta(days=float(day)), int(sign)) for day, sign in zip(high, found[changes + 1])))


def _instant(t) -> datetime:
    """The reverse of _times, for one moment."""
    utc = t.utc_datetime()
    if utc.year >= 1972:
        return utc
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(days=float(t.ut1) - 2440587.5)


def sunrise_sunset(start: datetime, end: datetime, latitude: float,
                   longitude: float) -> tuple[datetime | None, datetime | None]:
    """First sunrise and sunset between two moments: the Sun's upper edge on a sea-level horizon,
    with standard refraction (its centre 50 arcminutes below). None if it does not happen."""
    first, last = (_times((moment.astimezone(timezone.utc),))[0] for moment in (start, end))
    observer = _kernel()["earth"] + wgs84.latlon(latitude, longitude)
    found = []
    for search in (almanac.find_risings, almanac.find_settings):
        times, happens = search(observer, _kernel()["sun"], first, last)
        real = [_instant(t) for t, yes in zip(times, happens) if yes]
        found.append(real[0] if real else None)
    return found[0], found[1]


def _from_new_moon(moment: datetime) -> tuple[float, float]:
    """Degrees since the nearest new moon (negative before it), and the Sun's sidereal longitude."""
    t = _times((moment,))
    sun, moon = _tropical("Sun", t)[1][0], _tropical("Moon", t)[1][0]
    dpsi, _ = nutationlib.iau2000a_radians(t)
    offset = float(lahiri_ayanamsha(t.tt)[0] + np.degrees(dpsi)[0])
    return float((moon - sun + 180) % 360 - 180), float((sun - offset) % 360)


def new_moon(near: datetime) -> tuple[datetime, float]:
    """The new moon closest to a moment within a day or two of it, and the Sun's sidereal longitude then."""
    moment = near.astimezone(timezone.utc)
    for _ in range(20):
        gap, sun = _from_new_moon(moment)
        if abs(gap) < 1e-6:
            return moment, sun
        moment -= timedelta(days=gap / 12.190749)
    raise ArithmeticError("The new moon did not settle.")
