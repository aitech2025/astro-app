from app.db.base import Base
from app.db import models  # noqa: F401


def test_core_consumer_tables_are_registered():
    expected = {
        "users", "workspaces", "consents", "people", "birth_profiles",
        "calculation_profiles", "charts", "chart_calculations", "chart_facts",
        "knowledge_releases", "knowledge_sources", "knowledge_rules",
        "interpretations", "interpretation_rule_evidence", "reports",
        "plans", "entitlements", "subscriptions", "usage_events", "ai_runs",
        "audit_events",
    }
    assert expected.issubset(set(Base.metadata.tables))


def test_calculation_runs_are_replay_identifiable():
    table = Base.metadata.tables["chart_calculations"]
    unique_constraints = {
        tuple(column.name for column in constraint.columns)
        for constraint in table.constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }
    assert ("workspace_id", "input_hash", "engine_version") in unique_constraints


def test_usage_events_are_idempotent_per_workspace():
    table = Base.metadata.tables["usage_events"]
    unique_constraints = {
        tuple(column.name for column in constraint.columns)
        for constraint in table.constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }
    assert ("workspace_id", "idempotency_key") in unique_constraints
