"""Evaluate one system's rules over every chart that the birth details allow.

With an exact time there is one chart. Otherwise a rule counts only if it holds in all of them,
and a direction is given only if every one of them leads to the same direction.
"""
from dataclasses import dataclass

from app.domains.astronomy.chart import Chart
from app.domains.interpretation.rules import Rule, RulePack, Topic

# Brihat Jataka XX.11: how much of an effect comes to pass, by the planet's sign.
# The text gives no figure for a neutral sign.
_GOOD = {"exalted": "full", "moolatrikona": "three quarters", "own": "half", "friendly": "one quarter",
         "inimical": "less than one quarter", "debilitated": None, "neutral": "not graded"}
_BAD = {"debilitated": "full", "inimical": "three quarters", "friendly": "half", "own": "one quarter",
        "moolatrikona": "less than one quarter", "exalted": None, "neutral": "not graded"}


@dataclass(frozen=True)
class Finding:
    rule: Rule
    status: str  # applied, cancelled, uncertain, needs_birth_time
    strength: str | None = None


@dataclass(frozen=True)
class TopicResult:
    conclusion: str  # supportive, mixed, cautionary, abstained
    abstention_reason: str | None
    findings: tuple[Finding, ...]


def _strength(rule: Rule, chart: Chart) -> str | None:
    """The share of the effect that the source expects, or None when the effect fails."""
    if rule.scaled_by is None or rule.direction == "descriptive":
        return "not graded"
    if rule.direction == "cautionary":
        return "full" if chart.is_combust(rule.scaled_by) else _BAD[chart.dignity(rule.scaled_by)]
    return None if chart.is_combust(rule.scaled_by) else _GOOD[chart.dignity(rule.scaled_by)]


def _outcome(rule: Rule, chart: Chart) -> tuple[str, str | None]:
    if not all(c.holds(chart) for c in rule.conditions):
        return "not_met", None
    strength = _strength(rule, chart)
    return ("cancelled", None) if strength is None else ("applied", strength)


def _direction(rules: list[Rule]) -> str:
    """Draft reading, pending domain approval: any support and any caution together are mixed."""
    kinds = {r.direction for r in rules} - {"descriptive"}
    if not kinds:
        return "none"
    if kinds == {"favourable"}:
        return "supportive"
    return "cautionary" if kinds == {"cautionary"} else "mixed"


def evaluate(pack: RulePack, charts: list[Chart], topic: Topic, time_known: bool) -> TopicResult:
    rules = [r for r in pack.rules if topic in r.topics]
    if not rules:
        return TopicResult("abstained", "topic_not_covered", ())
    outcomes = {r.rule_id: [_outcome(r, chart) for chart in charts] for r in rules}
    findings = []
    for rule in rules:
        seen = {status for status, _ in outcomes[rule.rule_id]}
        if seen == {"not_met"}:
            continue
        if len(seen) > 1:
            known_gap = not time_known and rule.needs_rising_sign()
            findings.append(Finding(rule, "needs_birth_time" if known_gap else "uncertain"))
            continue
        strengths = {strength for _, strength in outcomes[rule.rule_id]}
        findings.append(Finding(rule, seen.pop(), strengths.pop() if len(strengths) == 1 else "varies"))

    directions = {
        _direction([r for r in rules if outcomes[r.rule_id][i][0] == "applied"]) for i in range(len(charts))}
    if len(directions) > 1:
        reason = "birth_time_needed" if not time_known else "birth_time_too_uncertain"
        return TopicResult("abstained", reason, tuple(findings))
    direction = directions.pop()
    if direction == "none":
        return TopicResult("abstained", "insufficient_evidence", tuple(findings))
    return TopicResult(direction, None, tuple(findings))
