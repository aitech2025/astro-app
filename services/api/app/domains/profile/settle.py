"""Keep only what is true at every possible birth moment, and note what is not."""
from collections.abc import Iterable, Sequence
from typing import Any


# What a row is called in the list of things that vary.
_ROW_NAMES = ("chart", "name", "planet", "karaka", "house")


def same(values: Iterable) -> Any | None:
    """The value, if there is only one."""
    found = list(dict.fromkeys(values))
    return found[0] if len(found) == 1 else None


def settle(values: Sequence[Any], stated: int | None, varies: dict[str, list], path: str = "") -> Any:
    """Combine one result per possible moment.

    A measurement keeps the value for the stated time, or none if no time was stated. Anything else
    that changes becomes None, and its possible values go into varies.
    """
    first = values[0]
    if all(value == first for value in values):
        return first
    if isinstance(first, dict):
        return {k: settle([v[k] for v in values], stated, varies, f"{path}.{k}" if path else k) for k in first}
    if isinstance(first, list) and len({len(v) for v in values}) == 1 and all(isinstance(x, dict) for x in first):
        return [settle(items, stated, varies, f"{path}.{next((first[i][k] for k in _ROW_NAMES if k in first[i]), i)}")
                for i, items in enumerate(zip(*values))]
    if any(isinstance(value, float) for value in values):
        return None if stated is None else values[stated]
    distinct = []
    for value in values:
        if value not in distinct:
            distinct.append(value)
    varies[path] = distinct
    return None
