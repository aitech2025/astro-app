# ADR-09: Source of planet positions

**Decided:** 2026-12-27
**Status:** Accepted for development. It costs nothing and can be replaced behind `ephemeris.py`.

## Decision

Use NASA JPL's DE421 planet data, read with Skyfield.

| Option | Licence | Result |
|---|---|---|
| Skyfield with DE421 | MIT; no fee | Chosen |
| Swiss Ephemeris | AGPL, or a paid licence for closed-source apps | Used only to make reference charts for tests |

## Accuracy

400 random moments and places from 1900 to 2026, between 60° north and south, were compared with Swiss Ephemeris (Moshier model):

| Item | Largest difference |
|---|---|
| Sun, planets and lunar node | Under 1 arcsecond |
| Moon | 2.3 arcseconds |
| Rising degree | 5.5 arcseconds |

One arcsecond is 1/3600 of a degree. A birth time that is one minute out moves the rising degree by about 900.

## Limits

- Births from 1900 onward. The data ends in 2053.
- Birthplaces beyond 66° north or south are refused.
- Before 1972, clock time is treated as Earth-rotation time, because leap seconds did not exist.

## Draft calculation settings

Lahiri ayanāṃśa, whole-sign houses, mean lunar nodes and a 365.25-day Vimśottarī year. A reviewer must approve them. Every result records them.
