# Astro Data Model Implementation

**Status:** The migration and tests pass on PostgreSQL 16. Repairs are needed before new tables or real user data: see the [data model review](DATA-MODEL-REVIEW.md).

## Domain boundaries

- **Identity:** `users` maps an authenticated OIDC subject to an Astro account. The identity provider remains replaceable.
- **Personal ownership:** one `workspaces` row per consumer account is the tenant boundary. The initial model intentionally does not expose team memberships or professional workspaces.
- **Readings:** `readings` keeps each finished engine result with the birth details it used. A trigger refuses updates, and a reading must belong to a person in the same workspace.
- **People:** `people` and `birth_profiles` separate a saved person from one set of birth inputs. A consumer can maintain their own profile and permitted family profiles.
- **Calculation:** `calculation_profiles`, `charts`, `chart_calculations`, and `chart_facts` separate calculation configuration, chart identity, immutable calculation executions, and queryable derived facts.
- **Knowledge:** `knowledge_sources`, `knowledge_rules`, and `knowledge_releases` hold source traceability and versioned publication state.
- **Interpretation:** `interpretations` and `interpretation_rule_evidence` store system-specific evaluator outputs and the exact rule evidence used.
- **Consumer output:** `reports` stores immutable content snapshots and object-storage references.
- **SaaS:** `plans`, `entitlements`, `subscriptions`, and `usage_events` support freemium and premium access without consultation workflows.
- **Governance:** `consents`, `ai_runs`, and `audit_events` provide consent, AI execution and audit records.

## Important invariants

1. Never accept `user_id` or `workspace_id` as proof of ownership from a client. Resolve the authenticated subject, then resolve its workspace on the server.
2. Every tenant-owned read and write must be workspace-scoped. PostgreSQL RLS and composite tenant foreign keys are planned hardening work; the current ORM foreign keys alone do **not** enforce tenant isolation.
3. Birth date, local wall-clock time, precision, uncertainty, coordinates and IANA timezone are preserved as entered. Unknown time stays null; never silently substitute noon.
4. A local birth time is not sufficient to derive a UTC instant without timezone/DST ambiguity handling. Resolve and persist the normalized instant only after validating ambiguous/nonexistent local times.
5. Calculation rows are append-only by application policy. Recalculation creates a new row; do not overwrite historical output.
6. Each calculation stores immutable input/settings snapshots, engine and ephemeris versions, and input/result hashes.
7. Interpretation stores the selected astrology system, evaluator version and knowledge release. Rule evidence points to a specific rule version.
8. AI output is explanatory only. It must cite structured interpretation evidence and must not calculate planetary positions or invent astrological rules.
9. Store minimal personal data in logs. Do not include raw birth details in analytics, traces or exception messages.
10. Knowledge source rights and edition verification are independent of whether a source is useful for research. Unverified content must not be promoted into a production release.

## Initial enum/value contracts

Use string values at the API boundary and validate against enums in application schemas.

| Field | Initial values |
|---|---|
| `time_precision` | `exact`, `rounded`, `approximate`, `unknown` |
| `chart_type` | `natal`, `transit`, `prashna`, `compatibility`, `rectification` |
| `system` | `parashari`, `kp`, `prashna` |
| `status` | domain-specific state machine; avoid one global status enum |
| `preferred_locale` | BCP-47 locale, initially `en`, `hi`, `te` |

## Deliberately deferred

- Authentication provider setup and web sign-in. Token checks and the first account and birth-profile endpoints are built.
- PostgreSQL RLS policies, composite workspace foreign keys and retention jobs.
- Praśna question/revision persistence and its event-time location snapshot.
- Conversation threads/messages and AI answer feedback.
- Payments provider webhook inbox, invoices/refunds and tax records.
- Report template catalogue and localized content review workflow.
- Place/geocoding catalogue and timezone/DST resolution service.
- Consultation, astrologer, booking and marketplace entities (out of initial scope).

## Local database setup

From `services/api`:

```bash
pip install -e ".[dev]"
docker compose -f ../../infra/docker-compose.yml up -d
alembic upgrade head
pytest
```

The first migration is a bootstrap baseline generated from the initial SQLAlchemy metadata. For subsequent changes, generate an Alembic revision, review the operations, and commit the explicit migration. Never use `Base.metadata.create_all` as an application startup mechanism.

## Implementation status

The ORM metadata currently includes identity, personal workspace, consent, people/birth profiles, calculation profiles, charts/calculations/facts, knowledge source/rule/release, interpretation/evidence, reports, plans/entitlements/subscriptions/usage, AI runs and audit events. The migration and tests were run against PostgreSQL 16 on 2026-12-27.
