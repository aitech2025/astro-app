"""What every system receives and returns."""
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from app.domains.astronomy.birth_time import BirthWindow
from app.domains.astronomy.chart import Chart
from app.domains.interpretation.evaluator import TopicResult
from app.domains.interpretation.rules import RulePack

TOPICS = ("career", "money", "home", "learning", "others")
TIMING_YEARS_AHEAD = 5


@dataclass(frozen=True)
class Moments:
    """The charts for every possible birth moment, as the calculation engine saved them."""

    window: BirthWindow
    charts: tuple[Any, ...]


@dataclass(frozen=True)
class Request:
    birth: Moments
    # None when the birth time is unknown or too uncertain for finely divided charts.
    finely: Moments | None
    today: Chart
    as_of: datetime
    allow_draft_rules: bool


@dataclass(frozen=True)
class SystemReading:
    results: dict[str, TopicResult]
    settings: dict[str, Any] = field(default_factory=dict)
    pack: RulePack | None = None
    chart: dict[str, Any] | None = None
    current_period: dict[str, Any] | None = None
    timing: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    movements: list[dict[str, Any]] = field(default_factory=list)


def abstain(reason: str) -> dict[str, TopicResult]:
    return {topic: TopicResult("abstained", reason, ()) for topic in TOPICS}


def usable(pack: RulePack, request: Request) -> bool:
    return pack.status == "approved" or request.allow_draft_rules


def same(values: Iterable) -> Any | None:
    """The value, if every possible chart agrees on it."""
    found = set(values)
    return found.pop() if len(found) == 1 else None
