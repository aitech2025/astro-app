"""The prediction engine: a calculated Vedic profile in, predictions out.

It calculates no positions of its own. The calculation engine (domains/profile) saves the charts for every
possible birth moment, and this engine reads them. Each system judges alone, then the conclusions are
combined. Deterministic: no clock, network, database or AI.
"""
import hashlib
import json
from datetime import datetime
from typing import Any

from app.domains.astronomy.birth_time import BirthWindow
from app.domains.astronomy.chart import Chart
from app.domains.astronomy.kp import KpChart
from app.domains.interpretation.consolidation import POLICY_VERSION, consolidate, shared_windows
from app.domains.interpretation.evaluator import Finding, TopicResult
from app.domains.interpretation.summary import summarise
from app.domains.interpretation.systems import READERS
from app.domains.interpretation.systems.base import TOPICS, Moments, Request, SystemReading

ENGINE_VERSION = "0.3.0"


def request_from(profile: dict[str, Any], today: Chart, as_of: datetime, allow_draft_rules: bool) -> Request:
    """Read the charts that the calculation engine saved in this profile."""
    saved = profile["candidates"]
    stated = saved["stated"] and datetime.fromisoformat(saved["stated"])

    def moments(rows: list[dict[str, Any]], chart) -> Moments:
        return Moments(BirthWindow(stated, tuple(datetime.fromisoformat(r["at"]) for r in rows)),
                       tuple(chart(r) for r in rows))

    return Request(
        moments(saved["moments"], lambda r: Chart(r["longitude"], r["speed"], r["ascendant"])),
        saved["kp_moments"] and moments(
            saved["kp_moments"], lambda r: KpChart(r["longitude"], r["speed"], tuple(r["cusps"]))),
        today, as_of, allow_draft_rules)


def predict(profile: dict[str, Any], today: Chart, as_of: datetime, allow_draft_rules: bool) -> dict[str, Any]:
    request = request_from(profile, today, as_of, allow_draft_rules)
    readings = {system: read(request) for system, read in READERS.items()}
    body = {
        "versions": {"engine": ENGINE_VERSION, "calculation_engine": profile["versions"]["engine"],
                     "ephemeris": profile["versions"]["ephemeris"],
                     "timezone_data": profile["versions"]["timezone_data"], "consolidation_policy": POLICY_VERSION},
        # Which saved calculation this rests on.
        "calculation": {"output_hash": profile["output_hash"]},
        "as_of": as_of.isoformat(),
        "birth_time_known": request.birth.window.stated is not None,
        "utc_instant": profile["candidates"]["stated"],
        "systems": {system: _system(reading) for system, reading in readings.items()},
        "themes": [_finding(f) for f in _applied(readings["parashari"].results["nature"])],
        "predictions": [_prediction(topic, readings) for topic in TOPICS],
    }
    # Kept with the result, so a saved reading keeps its wording when the wording code changes.
    body["consumer"] = summarise(body)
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
