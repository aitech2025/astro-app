# Astro Database Design

PostgreSQL is the transactional source of truth. Astro launches B2C: each account owns a personal workspace used as an internal isolation boundary. Professional multi-user workspaces and team collaboration are deferred. Use UUID primary keys, UTC timestamps, account/workspace-scoped constraints and JSONB only for versioned calculation payloads or flexible metadata.

## Identity and personal accounts
For MVP, create one personal workspace per consumer account. Keep workspace IDs as an internal ownership boundary so family profiles and future professional workspaces can be added without redesigning chart ownership. Workspace invitations, memberships and professional roles are deferred.
### users
id, auth_subject, email, display_name, preferred_locale, timezone, status, created_at, updated_at.

### workspaces
id, name, slug, workspace_type (personal/professional), owner_user_id, default_locale, settings, timestamps.

### workspace_memberships
id, workspace_id, user_id, role, status, joined_at; unique workspace_id + user_id.

### workspace_invitations
id, workspace_id, email, role, token_hash, expires_at, accepted_at, invited_by.

### consents
id, user_id, workspace_id nullable, purpose, notice_version, granted_at, withdrawn_at, metadata.

## People and birth profiles
### people
id, workspace_id, created_by, display_name, relationship_label, notes, visibility, timestamps, archived_at.

### birth_profiles
id, workspace_id, person_id, birth_date, local_birth_time nullable, time_precision (exact/rounded/approximate/unknown), time_uncertainty_minutes, place_label, latitude, longitude, iana_timezone, utc_instant nullable, input_provenance, notes, timestamps.

Preserve original input separately from normalized UTC instant. Unknown time must not become an invented time.

### profile_access_grants
id, workspace_id, birth_profile_id, grantee_user_id, permission, granted_by, expires_at, revoked_at.

## Calculation
### calculation_profiles
id, workspace_id nullable, name, system_scope, zodiac_type, ayanamsha_id, house_system, node_mode, ephemeris_provider, ephemeris_version, engine_version, settings JSONB, created_by, created_at.

### charts
id, workspace_id, person_id nullable, birth_profile_id nullable, chart_type (natal/transit/prashna/compatibility/rectification), label, created_by, created_at, archived_at.

### chart_calculations
id, workspace_id, chart_id, calculation_profile_id, settings_snapshot JSONB, input_snapshot JSONB, normalized_instant, latitude, longitude, timezone, engine_version, ephemeris_version, result JSONB, warnings JSONB, input_hash, result_hash, created_at.

### chart_facts
id, workspace_id, calculation_id, fact_type, subject_key, attribute_key, numeric_value, text_value, json_value, unit, source_path.

## Knowledge and interpretation
### knowledge_releases
id, version, status, git_commit_sha, content_checksum, published_at, published_by, release_notes.

### knowledge_sources
id, canonical_key, title, author, edition, publisher, language, publication_year, rights_status, verification_status, bibliographic_metadata.

### knowledge_rules
id, canonical_rule_id, system, domain, classification, status, conditions JSONB, interpretation JSONB, exceptions JSONB, source_refs JSONB, version, valid_from_release, valid_to_release, review_metadata.

### knowledge_concepts
id, canonical_key, concept_type, sanskrit_iast, sanskrit_devanagari, definition_key, attributes.

### knowledge_translations
id, concept_id, locale, display_term, definition, transliteration_style, review_status, source_ref.

### interpretations
id, workspace_id, chart_id, calculation_id, system, domain, knowledge_release_id, evaluator_version, input_snapshot JSONB, result JSONB, status, created_by, created_at.

### interpretation_rule_evidence
id, interpretation_id, rule_id, rule_version, evaluation_status, reason JSONB, source_refs JSONB, sequence_no.

### consolidated_predictions (planned)
id, workspace_id, question_id nullable, topic, period_start, period_end, period_timezone, agreement_label, outcome, shared_windows JSONB, policy_version, created_at. Immutable after completion.

### consolidated_prediction_members (planned)
id, consolidated_prediction_id, system, interpretation_id nullable, conclusion (supportive/mixed/cautionary/abstained), abstention_reason nullable; unique consolidated_prediction_id + system. One row per system, including systems that abstained.

## Praśna
### questions
id, workspace_id, person_id nullable, created_by, question_text, question_category, locale, query_local_datetime, query_timezone, query_utc_instant, latitude, longitude, place_label, method_settings JSONB, status, created_at.

### question_revisions
id, question_id, revision_no, question_text, category, reason, created_by, created_at.

## Consumer reports
### reports
id, workspace_id, person_id, chart_id, interpretation_id nullable, report_type, locale, status, content_snapshot JSONB, object_key, checksum, created_by, created_at, delivered_at.

### report_templates
id, workspace_id nullable, name, locale, schema JSONB, version, is_active.

Consultations, consultation notes and professional client-management tables are deferred until a separate product decision.

## SaaS
### plans
id, code, name, billing_interval, active, features JSONB.

### subscriptions
id, workspace_id, plan_id, provider, provider_customer_id, provider_subscription_id, status, current_period_start, current_period_end, trial_end, timestamps.

For B2C MVP, workspace_id points to the consumer's personal workspace; there are no team subscriptions.

### entitlements
id, plan_id, feature_key, limit_value, period, config JSONB.

### usage_events
id, workspace_id, actor_user_id, event_key, quantity, unit, idempotency_key, resource_type, resource_id, occurred_at, metadata JSONB. Unique workspace_id + idempotency_key. Append-only. Meter consumer entitlements such as AI credits and premium reports.

### invoices and webhook_events
Store provider IDs, currency, amounts, status, invoice URL and timestamps. Webhook provider_event_id is unique per provider.

## AI and audit
### ai_runs
id, workspace_id, actor_user_id, purpose, provider, model, prompt_version, input_reference, output JSONB, token_usage JSONB, cost, knowledge_release_id, created_at.

### audit_events
id, workspace_id, actor_user_id, action, resource_type, resource_id, occurred_at, ip_hash, user_agent_summary, metadata JSONB. Append-only.

## Required controls
- Enable PostgreSQL RLS on every tenant-owned table; set tenant context transactionally.
- Composite tenant foreign keys prevent cross-workspace references.
- Add indexes on workspace + created_at, person + chart, chart + calculation, system + domain + rule status.
- Avoid raw birth details in logs and analytics.
- Define retention/deletion for client data, reports, audit and billing records.
- Use forward migrations; stage destructive changes.
- Validate JSONB payloads against explicit schema versions.
