"""SQLAlchemy persistence models for Astro's consumer-first domain."""
import uuid
from datetime import date, datetime, time
from typing import Any
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, ForeignKeyConstraint, Index, Integer, Numeric, String, Text, Time, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

def uuid_pk():
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
def created_at():
    return mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
def updated_at():
    return mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

class User(Base):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = uuid_pk()
    auth_subject: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(120))
    preferred_locale: Mapped[str] = mapped_column(String(12), default="en", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)
    created_at: Mapped[datetime] = created_at()
    updated_at: Mapped[datetime] = updated_at()

class Workspace(Base):
    __tablename__ = "workspaces"
    id: Mapped[uuid.UUID] = uuid_pk()
    owner_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    workspace_type: Mapped[str] = mapped_column(String(24), default="personal", nullable=False)
    default_locale: Mapped[str] = mapped_column(String(12), default="en", nullable=False)
    settings: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = created_at()
    updated_at: Mapped[datetime] = updated_at()

class Consent(Base):
    __tablename__ = "consents"
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    purpose: Mapped[str] = mapped_column(String(64), nullable=False)
    notice_version: Mapped[str] = mapped_column(String(32), nullable=False)
    granted_at: Mapped[datetime] = created_at()
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, default=dict, nullable=False)

class Person(Base):
    __tablename__ = "people"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    relationship_label: Mapped[str | None] = mapped_column(String(40))
    notes: Mapped[str | None] = mapped_column(Text)
    visibility: Mapped[str] = mapped_column(String(20), default="private", nullable=False)
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = created_at()
    updated_at: Mapped[datetime] = updated_at()
    __table_args__ = (
        UniqueConstraint("workspace_id", "id", name="uq_people_workspace_id_id"),
        Index("ix_people_workspace_created", "workspace_id", "created_at"),
    )

class BirthProfile(Base):
    __tablename__ = "birth_profiles"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("people.id", ondelete="CASCADE"), nullable=False)
    birth_date: Mapped[date] = mapped_column(Date, nullable=False)
    local_birth_time: Mapped[time | None] = mapped_column(Time)
    time_precision: Mapped[str] = mapped_column(String(16), nullable=False)
    time_uncertainty_minutes: Mapped[int | None] = mapped_column(Integer)
    dst_fold: Mapped[int | None] = mapped_column(Integer)
    place_label: Mapped[str] = mapped_column(String(160), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    iana_timezone: Mapped[str] = mapped_column(String(64), nullable=False)
    utc_instant: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    input_provenance: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at()
    updated_at: Mapped[datetime] = updated_at()
    __table_args__ = (Index("ix_birth_profiles_workspace_person", "workspace_id", "person_id"),)

class Reading(Base):
    """One finished engine result, with the birth details it used. A database trigger refuses updates."""
    __tablename__ = "readings"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    person_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    birth_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    result: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    engine_version: Mapped[str] = mapped_column(String(48), nullable=False)
    # Covers the birth details and the result, so asking twice gives the same reading.
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = created_at()
    __table_args__ = (
        # The person must be in the same workspace. Deleting the person deletes their readings.
        ForeignKeyConstraint(["workspace_id", "person_id"], ["people.workspace_id", "people.id"],
                             name="fk_readings_person_in_workspace", ondelete="CASCADE"),
        UniqueConstraint("person_id", "content_hash", name="uq_readings_person_content"),
        Index("ix_readings_workspace_created", "workspace_id", "created_at"),
        Index("ix_readings_workspace_person", "workspace_id", "person_id"),
    )

class VedicProfile(Base):
    """One calculated profile, with the birth details it used. Editing them, or a new engine version,
    adds another row. A database trigger refuses updates."""
    __tablename__ = "vedic_profiles"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    person_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    birth_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    result: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    engine_version: Mapped[str] = mapped_column(String(48), nullable=False)
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    config_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    output_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = created_at()
    __table_args__ = (
        ForeignKeyConstraint(["workspace_id", "person_id"], ["people.workspace_id", "people.id"],
                             name="fk_vedic_profiles_person_in_workspace", ondelete="CASCADE"),
        UniqueConstraint("person_id", "input_hash", "config_hash", name="uq_vedic_profiles_person_inputs"),
        Index("ix_vedic_profiles_workspace_person", "workspace_id", "person_id"),
    )

class CalculationProfile(Base):
    __tablename__ = "calculation_profiles"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    system_scope: Mapped[str] = mapped_column(String(24), default="general", nullable=False)
    zodiac_type: Mapped[str] = mapped_column(String(16), default="sidereal", nullable=False)
    ayanamsha_id: Mapped[str] = mapped_column(String(48), default="lahiri", nullable=False)
    house_system: Mapped[str] = mapped_column(String(32), default="whole_sign", nullable=False)
    node_mode: Mapped[str] = mapped_column(String(16), default="true", nullable=False)
    ephemeris_provider: Mapped[str] = mapped_column(String(48), nullable=False)
    ephemeris_version: Mapped[str] = mapped_column(String(48), nullable=False)
    engine_version: Mapped[str] = mapped_column(String(48), nullable=False)
    settings: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    created_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = created_at()

class Chart(Base):
    __tablename__ = "charts"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    person_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("people.id", ondelete="SET NULL"))
    birth_profile_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("birth_profiles.id", ondelete="SET NULL"))
    chart_type: Mapped[str] = mapped_column(String(24), default="natal", nullable=False)
    label: Mapped[str | None] = mapped_column(String(120))
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at: Mapped[datetime] = created_at()
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

class ChartCalculation(Base):
    __tablename__ = "chart_calculations"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    chart_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("charts.id", ondelete="CASCADE"), nullable=False)
    calculation_profile_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("calculation_profiles.id", ondelete="RESTRICT"), nullable=False)
    settings_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    input_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    normalized_instant: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False)
    engine_version: Mapped[str] = mapped_column(String(48), nullable=False)
    ephemeris_version: Mapped[str] = mapped_column(String(48), nullable=False)
    result: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    warnings: Mapped[list[Any]] = mapped_column(JSONB, default=list, nullable=False)
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    result_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = created_at()
    __table_args__ = (UniqueConstraint("workspace_id", "input_hash", "engine_version", name="uq_calculation_replay"), Index("ix_calculations_chart_created", "chart_id", "created_at"))

class ChartFact(Base):
    __tablename__ = "chart_facts"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    calculation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("chart_calculations.id", ondelete="CASCADE"), nullable=False)
    fact_type: Mapped[str] = mapped_column(String(40), nullable=False)
    subject_key: Mapped[str] = mapped_column(String(64), nullable=False)
    attribute_key: Mapped[str] = mapped_column(String(64), nullable=False)
    numeric_value: Mapped[float | None] = mapped_column(Numeric(20, 8))
    text_value: Mapped[str | None] = mapped_column(Text)
    json_value: Mapped[dict[str, Any] | list[Any] | None] = mapped_column(JSONB)
    unit: Mapped[str | None] = mapped_column(String(24))
    source_path: Mapped[str | None] = mapped_column(String(160))

class KnowledgeRelease(Base):
    __tablename__ = "knowledge_releases"
    id: Mapped[uuid.UUID] = uuid_pk()
    version: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    git_commit_sha: Mapped[str | None] = mapped_column(String(64))
    content_checksum: Mapped[str | None] = mapped_column(String(64))
    release_notes: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    published_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = created_at()

class KnowledgeSource(Base):
    __tablename__ = "knowledge_sources"
    id: Mapped[uuid.UUID] = uuid_pk()
    canonical_key: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    author: Mapped[str | None] = mapped_column(String(200))
    edition: Mapped[str | None] = mapped_column(String(200))
    publisher: Mapped[str | None] = mapped_column(String(200))
    language: Mapped[str | None] = mapped_column(String(32))
    publication_year: Mapped[int | None] = mapped_column(Integer)
    rights_status: Mapped[str] = mapped_column(String(32), default="unverified", nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), default="unverified", nullable=False)
    bibliographic_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

class KnowledgeRule(Base):
    __tablename__ = "knowledge_rules"
    id: Mapped[uuid.UUID] = uuid_pk()
    canonical_rule_id: Mapped[str] = mapped_column(String(160), nullable=False)
    system: Mapped[str] = mapped_column(String(24), nullable=False)
    domain: Mapped[str] = mapped_column(String(64), nullable=False)
    classification: Mapped[str] = mapped_column(String(48), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="draft", nullable=False)
    conditions: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    interpretation: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    exceptions: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    source_refs: Mapped[list[Any]] = mapped_column(JSONB, default=list, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    valid_from_release_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("knowledge_releases.id", ondelete="RESTRICT"))
    valid_to_release_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("knowledge_releases.id", ondelete="RESTRICT"))
    review_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    __table_args__ = (UniqueConstraint("canonical_rule_id", "version", name="uq_knowledge_rule_version"), Index("ix_rules_system_domain_status", "system", "domain", "status"))

class Interpretation(Base):
    __tablename__ = "interpretations"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    chart_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("charts.id", ondelete="CASCADE"), nullable=False)
    calculation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("chart_calculations.id", ondelete="RESTRICT"), nullable=False)
    system: Mapped[str] = mapped_column(String(24), nullable=False)
    domain: Mapped[str] = mapped_column(String(64), nullable=False)
    knowledge_release_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("knowledge_releases.id", ondelete="RESTRICT"), nullable=False)
    evaluator_version: Mapped[str] = mapped_column(String(48), nullable=False)
    input_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    result: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="completed", nullable=False)
    created_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = created_at()

class InterpretationRuleEvidence(Base):
    __tablename__ = "interpretation_rule_evidence"
    id: Mapped[uuid.UUID] = uuid_pk()
    interpretation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("interpretations.id", ondelete="CASCADE"), nullable=False)
    rule_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("knowledge_rules.id", ondelete="RESTRICT"), nullable=False)
    rule_version: Mapped[int] = mapped_column(Integer, nullable=False)
    evaluation_status: Mapped[str] = mapped_column(String(24), nullable=False)
    reason: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    source_refs: Mapped[list[Any]] = mapped_column(JSONB, default=list, nullable=False)
    sequence_no: Mapped[int] = mapped_column(Integer, nullable=False)

class ConsumerReport(Base):
    __tablename__ = "reports"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("people.id", ondelete="RESTRICT"), nullable=False)
    chart_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("charts.id", ondelete="RESTRICT"), nullable=False)
    interpretation_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("interpretations.id", ondelete="SET NULL"))
    report_type: Mapped[str] = mapped_column(String(48), nullable=False)
    locale: Mapped[str] = mapped_column(String(12), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="queued", nullable=False)
    content_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    object_key: Mapped[str | None] = mapped_column(String(512))
    checksum: Mapped[str | None] = mapped_column(String(64))
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at: Mapped[datetime] = created_at()
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

class Plan(Base):
    __tablename__ = "plans"
    id: Mapped[uuid.UUID] = uuid_pk()
    code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    billing_interval: Mapped[str] = mapped_column(String(20), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    features: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

class Subscription(Base):
    __tablename__ = "subscriptions"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("plans.id", ondelete="RESTRICT"), nullable=False)
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    provider_customer_id: Mapped[str | None] = mapped_column(String(160))
    provider_subscription_id: Mapped[str | None] = mapped_column(String(160), unique=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    current_period_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    current_period_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    trial_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = created_at()
    updated_at: Mapped[datetime] = updated_at()

class Entitlement(Base):
    __tablename__ = "entitlements"
    id: Mapped[uuid.UUID] = uuid_pk()
    plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("plans.id", ondelete="CASCADE"), nullable=False)
    feature_key: Mapped[str] = mapped_column(String(80), nullable=False)
    limit_value: Mapped[int | None] = mapped_column(Integer)
    period: Mapped[str | None] = mapped_column(String(20))
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    __table_args__ = (UniqueConstraint("plan_id", "feature_key", name="uq_plan_entitlement"),)

class UsageEvent(Base):
    __tablename__ = "usage_events"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    event_key: Mapped[str] = mapped_column(String(80), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit: Mapped[str] = mapped_column(String(24), default="unit", nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(160), nullable=False)
    resource_type: Mapped[str | None] = mapped_column(String(48))
    resource_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    occurred_at: Mapped[datetime] = created_at()
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, default=dict, nullable=False)
    __table_args__ = (UniqueConstraint("workspace_id", "idempotency_key", name="uq_usage_idempotency"),)

class AiRun(Base):
    __tablename__ = "ai_runs"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    purpose: Mapped[str] = mapped_column(String(48), nullable=False)
    provider: Mapped[str] = mapped_column(String(48), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(48), nullable=False)
    input_reference: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    output: Mapped[dict[str, Any] | list[Any]] = mapped_column(JSONB, nullable=False)
    token_usage: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    cost: Mapped[float | None] = mapped_column(Numeric(12, 6))
    knowledge_release_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("knowledge_releases.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = created_at()

class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[uuid.UUID] = uuid_pk()
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(48), nullable=False)
    resource_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    occurred_at: Mapped[datetime] = created_at()
    ip_hash: Mapped[str | None] = mapped_column(String(128))
    user_agent_summary: Mapped[str | None] = mapped_column(String(240))
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, default=dict, nullable=False)
    __table_args__ = (Index("ix_audit_workspace_time", "workspace_id", "occurred_at"),)
