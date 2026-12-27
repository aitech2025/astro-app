"""Local birth time to UTC, and the instants a chart must hold for when time is uncertain."""
import math
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache
from importlib.metadata import version
from importlib.resources import files
from zoneinfo import ZoneInfo

# An unknown or approximate time is tested at least this often. The rising sign lasts far longer.
SAMPLE_STEP = timedelta(minutes=4)


class BirthTimeError(ValueError):
    """A local time that does not exist, or that needs the caller to choose an occurrence."""


@lru_cache(maxsize=None)
def pinned_zone(name: str) -> ZoneInfo:
    """Read the zone from the pinned tzdata package, so results do not depend on the server."""
    path = files("tzdata") / "zoneinfo"
    for part in name.split("/"):
        path = path / part
    try:
        with path.open("rb") as handle:
            return ZoneInfo.from_file(handle, key=name)
    except OSError as exc:
        raise BirthTimeError("This timezone is not supported.") from exc


def timezone_data_version() -> str:
    return version("tzdata")


def resolve_local(local: datetime, zone: ZoneInfo, fold: int | None = None) -> datetime:
    candidates = [local.replace(tzinfo=zone, fold=f) for f in (0, 1)]
    valid = [c for c in candidates
             if c.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) == local]
    if not valid:
        raise BirthTimeError("This local birth time does not exist because of a daylight-saving clock change.")
    if len({c.utcoffset() for c in valid}) > 1:
        if fold is None:
            raise BirthTimeError("This local time occurs twice. Select the first or second occurrence.")
        chosen = next(c for c in valid if c.fold == fold)
    else:
        if fold is not None:
            raise BirthTimeError("DST occurrence selection is only needed for an ambiguous local time.")
        chosen = valid[0]
    return chosen.astimezone(timezone.utc)


@dataclass(frozen=True)
class BirthWindow:
    """stated is None when the time is unknown. No stand-in time is ever used."""

    stated: datetime | None
    samples: tuple[datetime, ...]


def birth_window(day: date, local_time: time | None, zone_name: str, fold: int | None,
                 margin_minutes: int, step: timedelta = SAMPLE_STEP) -> BirthWindow:
    zone = pinned_zone(zone_name)
    if local_time is None:
        # Midnight can be skipped by a clock change; converting through UTC still gives the day's edge.
        first = datetime.combine(day, time(0), zone).astimezone(timezone.utc)
        last = datetime.combine(day + timedelta(days=1), time(0), zone).astimezone(timezone.utc)
        return BirthWindow(None, _spread(first, last, step))
    stated = resolve_local(datetime.combine(day, local_time), zone, fold)
    if margin_minutes == 0:
        return BirthWindow(stated, (stated,))
    margin = timedelta(minutes=margin_minutes)
    around = {stated, *_spread(stated - margin, stated + margin, step)}
    return BirthWindow(stated, tuple(sorted(around)))


def _spread(first: datetime, last: datetime, step: timedelta) -> tuple[datetime, ...]:
    steps = max(1, math.ceil((last - first) / step))
    return tuple(first + (last - first) * i / steps for i in range(steps + 1))
