"""Birth details in, one consolidated prediction out. Deterministic: no clock, network or database.

Stages: check the input, let each system calculate and judge on its own, then combine conclusions.
"""
import hashlib
import json
from datetime import datetime
from typing import Any

from app.domains.astronomy.birth_time import birth_window, timezone_data_version
from app.domains.astronomy.ephemeris import ephemeris_version
from app.domains.interpretation.consolidation import POLICY_VERSION, consolidate, shared_windows
from app.domains.interpretation.evaluator import Finding, TopicResult
from app.domains.interpretation.systems import READERS
from app.domains.interpretation.systems.base import TOPICS, BirthInput, Request, SystemReading

ENGINE_VERSION = "0.2.0"
MAX_LATITUDE = 66.0

__all__ = ["BirthInput", "UnsupportedPlace", "check_place", "predict"]


class UnsupportedPlace(ValueError):
    pass


def check_place(latitude: float) -> None:
    if abs(latitude) > MAX_LATITUDE:
        raise UnsupportedPlace("Birthplaces inside the polar circles are not supported yet.")


def predict(birth: BirthInput, as_of: datetime, allow_draft_rules: bool) -> dict[str, Any]:
    check_place(birth.latitude)
    stated = birth_window(birth.birth_date, birth.local_birth_time, birth.iana_timezone,
                          birth.dst_fold, 0).stated
    request = Request(birth, as_of, allow_draft_rules)
    readings = {system: read(request) for system, read in READERS.items()}
    body = {
        "versions": {"engine": ENGINE_VERSION, "ephemeris": ephemeris_version(),
                     "timezone_data": timezone_data_version(), "consolidation_policy": POLICY_VERSION},
        "as_of": as_of.isoformat(),
        "birth_time_known": stated is not None,
        "utc_instant": stated.isoformat() if stated else None,
        "systems": {system: _system(reading) for system, reading in readings.items()},
        "themes": [_finding(f) for f in _applied(readings["parashari"].results["nature"])],
        "predictions": [_prediction(topic, readings) for topic in TOPICS],
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {**body, "result_hash": hashlib.sha256(canonical.encode()).hexdigest()}


def _system(reading: SystemReading) -> dict[str, Any]:
    """What a system calculated. Its conclusions are listed under each prediction."""
    pack = reading.pack
    return {"settings": reading.settings,
            "rule_pack": pack and f"{pack.pack_id} {pack.version}",
            "rule_pack_status": pack and pack.status,
            "chart": reading.chart, "current_period": reading.current_period,
            "movements": reading.movements}


def _applied(result: TopicResult) -> list[Finding]:
    return [f for f in result.findings if f.status == "applied"]


def _finding(f: Finding) -> dict[str, Any]:
    return {"rule_id": f.rule.rule_id, "text": f.rule.text, "direction": f.rule.direction,
            "status": f.status, "strength": f.strength, "planet": f.rule.scaled_by,
            "source": {"locator": f.rule.source.locator, "quote": f.rule.source.quote}}


def _prediction(topic: str, readings: dict[str, SystemReading]) -> dict[str, Any]:
    conclusions = {system: r.results[topic].conclusion for system, r in readings.items()}
    timing = {system: r.timing.get(topic, []) for system, r in readings.items()}
    combined = consolidate(conclusions)
    return {
        "topic": topic,
        "outcome": combined.outcome,
        "agreement_label": combined.label,
        "systems_answered": combined.answered,
        "shared_timing": shared_windows(combined.outcome, conclusions, timing),
        "systems": [{"system": system, "conclusion": conclusions[system],
                     "abstention_reason": r.results[topic].abstention_reason,
                     "findings": [_finding(f) for f in r.results[topic].findings],
                     "timing": timing[system]} for system, r in readings.items()],
    }
