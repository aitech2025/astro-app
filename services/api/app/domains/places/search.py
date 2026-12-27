"""Offline place search. Data: GeoNames (https://www.geonames.org), CC BY 4.0, trimmed."""
import gzip
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files


@dataclass(frozen=True)
class Place:
    id: int
    name: str
    region: str
    country: str
    latitude: float
    longitude: float
    iana_timezone: str
    population: int

    @property
    def label(self) -> str:
        return ", ".join(part for part in (self.name, self.region, self.country) if part)


def _fold(value: str) -> str:
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return " ".join(plain.casefold().split())


@lru_cache(maxsize=1)
def _load() -> tuple[dict[int, Place], dict[str, list[Place]]]:
    raw = gzip.decompress((files(__package__) / "places.tsv.gz").read_bytes()).decode()
    places, index = {}, defaultdict(list)
    for line in raw.split("\n"):
        pid, name, region, country, lat, lon, zone, population, aliases = line.split("\t")
        place = Place(int(pid), name, region, country, float(lat), float(lon), zone, int(population))
        places[place.id] = place
        for key in {_fold(name), *(_fold(a) for a in aliases.split("|") if a)}:
            index[key].append(place)
    return places, dict(index)


def get_place(place_id: int) -> Place | None:
    return _load()[0].get(place_id)


def search_places(query: str, limit: int = 10) -> list[Place]:
    """Exact name or alias first, then names that start with the query; larger places first.

    "Town, State" or "Town, Country" narrows the result.
    """
    name, *context = [_fold(part) for part in query.split(",")]
    context = [part for part in context if part]
    if len(name) < 2:
        return []
    _, index = _load()

    def fits(place: Place) -> bool:
        where = _fold(f"{place.region} {place.country}")
        return all(part in where for part in context)

    def ranked(items) -> list[Place]:
        return sorted(filter(fits, set(items)), key=lambda p: (-p.population, p.id))

    exact = ranked(index.get(name, []))
    if len(exact) >= limit:
        return exact[:limit]
    partial = ranked(p for key, items in index.items() if key.startswith(name) for p in items)
    return (exact + [p for p in partial if p not in exact])[:limit]
