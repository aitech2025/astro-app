"""Initial Astro consumer schema: 21 tables.

Frozen. It lists its own operations and never reads the models, so later tables cannot change it.
Add new tables in new migrations.
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_consumer_foundation"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('knowledge_sources',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('canonical_key', sa.String(length=120), nullable=False),
        sa.Column('title', sa.String(length=300), nullable=False),
        sa.Column('author', sa.String(length=200), nullable=True),
        sa.Column('edition', sa.String(length=200), nullable=True),
        sa.Column('publisher', sa.String(length=200), nullable=True),
        sa.Column('language', sa.String(length=32), nullable=True),
        sa.Column('publication_year', sa.Integer(), nullable=True),
        sa.Column('rights_status', sa.String(length=32), nullable=False),
        sa.Column('verification_status', sa.String(length=32), nullable=False),
        sa.Column('bibliographic_metadata', postgresql.JSONB(), nullable=False),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_knowledge_sources')),
        sa.UniqueConstraint('canonical_key', name=op.f('uq_knowledge_sources_canonical_key'))
    )
    op.create_table('plans',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('code', sa.String(length=48), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('billing_interval', sa.String(length=20), nullable=False),
        sa.Column('active', sa.Boolean(), nullable=False),
        sa.Column('features', postgresql.JSONB(), nullable=False),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_plans')),
        sa.UniqueConstraint('code', name=op.f('uq_plans_code'))
    )
    op.create_table('users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('auth_subject', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=320), nullable=False),
        sa.Column('display_name', sa.String(length=120), nullable=True),
        sa.Column('preferred_locale', sa.String(length=12), nullable=False),
        sa.Column('timezone', sa.String(length=64), nullable=False),
        sa.Column('status', sa.String(length=24), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_users')),
        sa.UniqueConstraint('auth_subject', name=op.f('uq_users_auth_subject')),
        sa.UniqueConstraint('email', name=op.f('uq_users_email'))
    )
    op.create_table('consents',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('purpose', sa.String(length=64), nullable=False),
        sa.Column('notice_version', sa.String(length=32), nullable=False),
        sa.Column('granted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('withdrawn_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('metadata', postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_consents_user_id_users'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_consents'))
    )
    op.create_table('entitlements',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('plan_id', sa.UUID(), nullable=False),
        sa.Column('feature_key', sa.String(length=80), nullable=False),
        sa.Column('limit_value', sa.Integer(), nullable=True),
        sa.Column('period', sa.String(length=20), nullable=True),
        sa.Column('config', postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(['plan_id'], ['plans.id'], name=op.f('fk_entitlements_plan_id_plans'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_entitlements')),
        sa.UniqueConstraint('plan_id', 'feature_key', name='uq_plan_entitlement')
    )
    op.create_table('knowledge_releases',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('version', sa.String(length=48), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('git_commit_sha', sa.String(length=64), nullable=True),
        sa.Column('content_checksum', sa.String(length=64), nullable=True),
        sa.Column('release_notes', sa.Text(), nullable=True),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('published_by', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['published_by'], ['users.id'], name=op.f('fk_knowledge_releases_published_by_users'), ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_knowledge_releases')),
        sa.UniqueConstraint('version', name=op.f('uq_knowledge_releases_version'))
    )
    op.create_table('workspaces',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('owner_user_id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('workspace_type', sa.String(length=24), nullable=False),
        sa.Column('default_locale', sa.String(length=12), nullable=False),
        sa.Column('settings', postgresql.JSONB(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['owner_user_id'], ['users.id'], name=op.f('fk_workspaces_owner_user_id_users'), ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_workspaces')),
        sa.UniqueConstraint('owner_user_id', name=op.f('uq_workspaces_owner_user_id'))
    )
    op.create_table('ai_runs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('actor_user_id', sa.UUID(), nullable=True),
        sa.Column('purpose', sa.String(length=48), nullable=False),
        sa.Column('provider', sa.String(length=48), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('prompt_version', sa.String(length=48), nullable=False),
        sa.Column('input_reference', postgresql.JSONB(), nullable=False),
        sa.Column('output', postgresql.JSONB(), nullable=False),
        sa.Column('token_usage', postgresql.JSONB(), nullable=False),
        sa.Column('cost', sa.Numeric(precision=12, scale=6), nullable=True),
        sa.Column('knowledge_release_id', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['actor_user_id'], ['users.id'], name=op.f('fk_ai_runs_actor_user_id_users'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['knowledge_release_id'], ['knowledge_releases.id'], name=op.f('fk_ai_runs_knowledge_release_id_knowledge_releases'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_ai_runs_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_ai_runs'))
    )
    op.create_table('audit_events',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('actor_user_id', sa.UUID(), nullable=True),
        sa.Column('action', sa.String(length=80), nullable=False),
        sa.Column('resource_type', sa.String(length=48), nullable=False),
        sa.Column('resource_id', sa.UUID(), nullable=True),
        sa.Column('occurred_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('ip_hash', sa.String(length=128), nullable=True),
        sa.Column('user_agent_summary', sa.String(length=240), nullable=True),
        sa.Column('metadata', postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(['actor_user_id'], ['users.id'], name=op.f('fk_audit_events_actor_user_id_users'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_audit_events_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_audit_events'))
    )
    op.create_index('ix_audit_workspace_time', 'audit_events', ['workspace_id', 'occurred_at'], unique=False)
    op.create_table('calculation_profiles',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=True),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('system_scope', sa.String(length=24), nullable=False),
        sa.Column('zodiac_type', sa.String(length=16), nullable=False),
        sa.Column('ayanamsha_id', sa.String(length=48), nullable=False),
        sa.Column('house_system', sa.String(length=32), nullable=False),
        sa.Column('node_mode', sa.String(length=16), nullable=False),
        sa.Column('ephemeris_provider', sa.String(length=48), nullable=False),
        sa.Column('ephemeris_version', sa.String(length=48), nullable=False),
        sa.Column('engine_version', sa.String(length=48), nullable=False),
        sa.Column('settings', postgresql.JSONB(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], name=op.f('fk_calculation_profiles_created_by_users'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_calculation_profiles_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_calculation_profiles'))
    )
    op.create_table('knowledge_rules',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('canonical_rule_id', sa.String(length=160), nullable=False),
        sa.Column('system', sa.String(length=24), nullable=False),
        sa.Column('domain', sa.String(length=64), nullable=False),
        sa.Column('classification', sa.String(length=48), nullable=False),
        sa.Column('status', sa.String(length=24), nullable=False),
        sa.Column('conditions', postgresql.JSONB(), nullable=False),
        sa.Column('interpretation', postgresql.JSONB(), nullable=False),
        sa.Column('exceptions', postgresql.JSONB(), nullable=False),
        sa.Column('source_refs', postgresql.JSONB(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.Column('valid_from_release_id', sa.UUID(), nullable=True),
        sa.Column('valid_to_release_id', sa.UUID(), nullable=True),
        sa.Column('review_metadata', postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(['valid_from_release_id'], ['knowledge_releases.id'], name=op.f('fk_knowledge_rules_valid_from_release_id_knowledge_releases'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['valid_to_release_id'], ['knowledge_releases.id'], name=op.f('fk_knowledge_rules_valid_to_release_id_knowledge_releases'), ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_knowledge_rules')),
        sa.UniqueConstraint('canonical_rule_id', 'version', name='uq_knowledge_rule_version')
    )
    op.create_index('ix_rules_system_domain_status', 'knowledge_rules', ['system', 'domain', 'status'], unique=False)
    op.create_table('people',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('display_name', sa.String(length=100), nullable=False),
        sa.Column('relationship_label', sa.String(length=40), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('visibility', sa.String(length=20), nullable=False),
        sa.Column('archived_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], name=op.f('fk_people_created_by_users'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_people_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_people'))
    )
    op.create_index('ix_people_workspace_created', 'people', ['workspace_id', 'created_at'], unique=False)
    op.create_table('subscriptions',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('plan_id', sa.UUID(), nullable=False),
        sa.Column('provider', sa.String(length=32), nullable=False),
        sa.Column('provider_customer_id', sa.String(length=160), nullable=True),
        sa.Column('provider_subscription_id', sa.String(length=160), nullable=True),
        sa.Column('status', sa.String(length=24), nullable=False),
        sa.Column('current_period_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('current_period_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('trial_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['plan_id'], ['plans.id'], name=op.f('fk_subscriptions_plan_id_plans'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_subscriptions_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_subscriptions')),
        sa.UniqueConstraint('provider_subscription_id', name=op.f('uq_subscriptions_provider_subscription_id'))
    )
    op.create_table('usage_events',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('actor_user_id', sa.UUID(), nullable=True),
        sa.Column('event_key', sa.String(length=80), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('unit', sa.String(length=24), nullable=False),
        sa.Column('idempotency_key', sa.String(length=160), nullable=False),
        sa.Column('resource_type', sa.String(length=48), nullable=True),
        sa.Column('resource_id', sa.UUID(), nullable=True),
        sa.Column('occurred_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('metadata', postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(['actor_user_id'], ['users.id'], name=op.f('fk_usage_events_actor_user_id_users'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_usage_events_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_usage_events')),
        sa.UniqueConstraint('workspace_id', 'idempotency_key', name='uq_usage_idempotency')
    )
    op.create_table('birth_profiles',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('person_id', sa.UUID(), nullable=False),
        sa.Column('birth_date', sa.Date(), nullable=False),
        sa.Column('local_birth_time', sa.Time(), nullable=True),
        sa.Column('time_precision', sa.String(length=16), nullable=False),
        sa.Column('time_uncertainty_minutes', sa.Integer(), nullable=True),
        sa.Column('dst_fold', sa.Integer(), nullable=True),
        sa.Column('place_label', sa.String(length=160), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('iana_timezone', sa.String(length=64), nullable=False),
        sa.Column('utc_instant', sa.DateTime(timezone=True), nullable=True),
        sa.Column('input_provenance', postgresql.JSONB(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['person_id'], ['people.id'], name=op.f('fk_birth_profiles_person_id_people'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_birth_profiles_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_birth_profiles'))
    )
    op.create_index('ix_birth_profiles_workspace_person', 'birth_profiles', ['workspace_id', 'person_id'], unique=False)
    op.create_table('charts',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('person_id', sa.UUID(), nullable=True),
        sa.Column('birth_profile_id', sa.UUID(), nullable=True),
        sa.Column('chart_type', sa.String(length=24), nullable=False),
        sa.Column('label', sa.String(length=120), nullable=True),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('archived_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['birth_profile_id'], ['birth_profiles.id'], name=op.f('fk_charts_birth_profile_id_birth_profiles'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], name=op.f('fk_charts_created_by_users'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['person_id'], ['people.id'], name=op.f('fk_charts_person_id_people'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_charts_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_charts'))
    )
    op.create_table('chart_calculations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('chart_id', sa.UUID(), nullable=False),
        sa.Column('calculation_profile_id', sa.UUID(), nullable=False),
        sa.Column('settings_snapshot', postgresql.JSONB(), nullable=False),
        sa.Column('input_snapshot', postgresql.JSONB(), nullable=False),
        sa.Column('normalized_instant', sa.DateTime(timezone=True), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('timezone', sa.String(length=64), nullable=False),
        sa.Column('engine_version', sa.String(length=48), nullable=False),
        sa.Column('ephemeris_version', sa.String(length=48), nullable=False),
        sa.Column('result', postgresql.JSONB(), nullable=False),
        sa.Column('warnings', postgresql.JSONB(), nullable=False),
        sa.Column('input_hash', sa.String(length=64), nullable=False),
        sa.Column('result_hash', sa.String(length=64), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['calculation_profile_id'], ['calculation_profiles.id'], name=op.f('fk_chart_calculations_calculation_profile_id_calculation_profiles'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['chart_id'], ['charts.id'], name=op.f('fk_chart_calculations_chart_id_charts'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_chart_calculations_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_chart_calculations')),
        sa.UniqueConstraint('workspace_id', 'input_hash', 'engine_version', name='uq_calculation_replay')
    )
    op.create_index('ix_calculations_chart_created', 'chart_calculations', ['chart_id', 'created_at'], unique=False)
    op.create_table('chart_facts',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('calculation_id', sa.UUID(), nullable=False),
        sa.Column('fact_type', sa.String(length=40), nullable=False),
        sa.Column('subject_key', sa.String(length=64), nullable=False),
        sa.Column('attribute_key', sa.String(length=64), nullable=False),
        sa.Column('numeric_value', sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column('text_value', sa.Text(), nullable=True),
        sa.Column('json_value', postgresql.JSONB(), nullable=True),
        sa.Column('unit', sa.String(length=24), nullable=True),
        sa.Column('source_path', sa.String(length=160), nullable=True),
        sa.ForeignKeyConstraint(['calculation_id'], ['chart_calculations.id'], name=op.f('fk_chart_facts_calculation_id_chart_calculations'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_chart_facts_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_chart_facts'))
    )
    op.create_table('interpretations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('chart_id', sa.UUID(), nullable=False),
        sa.Column('calculation_id', sa.UUID(), nullable=False),
        sa.Column('system', sa.String(length=24), nullable=False),
        sa.Column('domain', sa.String(length=64), nullable=False),
        sa.Column('knowledge_release_id', sa.UUID(), nullable=False),
        sa.Column('evaluator_version', sa.String(length=48), nullable=False),
        sa.Column('input_snapshot', postgresql.JSONB(), nullable=False),
        sa.Column('result', postgresql.JSONB(), nullable=False),
        sa.Column('status', sa.String(length=24), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['calculation_id'], ['chart_calculations.id'], name=op.f('fk_interpretations_calculation_id_chart_calculations'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['chart_id'], ['charts.id'], name=op.f('fk_interpretations_chart_id_charts'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], name=op.f('fk_interpretations_created_by_users'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['knowledge_release_id'], ['knowledge_releases.id'], name=op.f('fk_interpretations_knowledge_release_id_knowledge_releases'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_interpretations_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_interpretations'))
    )
    op.create_table('interpretation_rule_evidence',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('interpretation_id', sa.UUID(), nullable=False),
        sa.Column('rule_id', sa.UUID(), nullable=False),
        sa.Column('rule_version', sa.Integer(), nullable=False),
        sa.Column('evaluation_status', sa.String(length=24), nullable=False),
        sa.Column('reason', postgresql.JSONB(), nullable=False),
        sa.Column('source_refs', postgresql.JSONB(), nullable=False),
        sa.Column('sequence_no', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['interpretation_id'], ['interpretations.id'], name=op.f('fk_interpretation_rule_evidence_interpretation_id_interpretations'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['rule_id'], ['knowledge_rules.id'], name=op.f('fk_interpretation_rule_evidence_rule_id_knowledge_rules'), ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_interpretation_rule_evidence'))
    )
    op.create_table('reports',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('workspace_id', sa.UUID(), nullable=False),
        sa.Column('person_id', sa.UUID(), nullable=False),
        sa.Column('chart_id', sa.UUID(), nullable=False),
        sa.Column('interpretation_id', sa.UUID(), nullable=True),
        sa.Column('report_type', sa.String(length=48), nullable=False),
        sa.Column('locale', sa.String(length=12), nullable=False),
        sa.Column('status', sa.String(length=24), nullable=False),
        sa.Column('content_snapshot', postgresql.JSONB(), nullable=False),
        sa.Column('object_key', sa.String(length=512), nullable=True),
        sa.Column('checksum', sa.String(length=64), nullable=True),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('delivered_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['chart_id'], ['charts.id'], name=op.f('fk_reports_chart_id_charts'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], name=op.f('fk_reports_created_by_users'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['interpretation_id'], ['interpretations.id'], name=op.f('fk_reports_interpretation_id_interpretations'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['person_id'], ['people.id'], name=op.f('fk_reports_person_id_people'), ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], name=op.f('fk_reports_workspace_id_workspaces'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_reports'))
    )


def downgrade() -> None:
    op.drop_table('reports')
    op.drop_table('interpretation_rule_evidence')
    op.drop_table('interpretations')
    op.drop_table('chart_facts')
    op.drop_index('ix_calculations_chart_created', table_name='chart_calculations')
    op.drop_table('chart_calculations')
    op.drop_table('charts')
    op.drop_index('ix_birth_profiles_workspace_person', table_name='birth_profiles')
    op.drop_table('birth_profiles')
    op.drop_table('usage_events')
    op.drop_table('subscriptions')
    op.drop_index('ix_people_workspace_created', table_name='people')
    op.drop_table('people')
    op.drop_index('ix_rules_system_domain_status', table_name='knowledge_rules')
    op.drop_table('knowledge_rules')
    op.drop_table('calculation_profiles')
    op.drop_index('ix_audit_workspace_time', table_name='audit_events')
    op.drop_table('audit_events')
    op.drop_table('ai_runs')
    op.drop_table('workspaces')
    op.drop_table('knowledge_releases')
    op.drop_table('entitlements')
    op.drop_table('consents')
    op.drop_table('users')
    op.drop_table('plans')
    op.drop_table('knowledge_sources')
