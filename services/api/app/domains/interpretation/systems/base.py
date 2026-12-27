"""What every system receives and returns."""
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime, time
from typing import Any

from app.domains.interpretation.evaluator import TopicResult
from app.domains.interpretation.rules import RulePack

TOPICS = ("career", "money")
TIMING_YEARS_AHEAD = 5
VIMSHOTTARI_YEAR_DAYS = 365.25
ROUNDED_TIME_MARGIN_MINUTES = 15


@dataclass(frozen=True)
class BirthInput:
    birth_date: date
    local_birth_time: time | None
    time_precision: str
    time_uncertainty_minutes: int | None
    dst_fold: int | None
    latitude: float
    longitude: float
    iana_timezone: str

    @property
    def margin_minutes(self) -> int:
        return {"rounded": ROUNDED_TIME_MARGIN_MINUTES,
                "approximate": self.time_uncertainty_minutes or 0}.get(self.time_precision, 0)


@dataclass(frozen=True)
class Request:
    birth: BirthInput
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
