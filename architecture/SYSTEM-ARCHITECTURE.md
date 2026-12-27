# Astro System Architecture

## Architecture choice
Use a modular monolith initially, with independently deployed workers for long-running jobs. Extract services only when scale, reliability or security justifies it.

## Layers
1. Web client: Next.js + TypeScript.
2. Mobile client: Expo + React Native.
3. API: FastAPI, REST under /api/v1, OpenAPI 3.1.
4. Domain modules: identity, tenancy, profiles, charts, calculations, Parāśari, KP, Praśna, knowledge, reports, AI, billing, audit.
5. Worker: report rendering, large calculations, AI generation, imports and notifications.
6. Data: PostgreSQL, object storage; Redis/queue only where needed.

## Core boundaries
### Calculation domain
An ephemeris adapter, timezone/place normalization, chart orchestrator, divisional chart, daśā, transit and KP subdivision modules. Pure functions receive explicit settings. Persist input/settings snapshots, engine and ephemeris versions, warnings and result hash.

Review Swiss Ephemeris licensing and commercial deployment obligations before choosing it for production. Do not assume an open-source library automatically permits proprietary SaaS use.

### Interpretation domain
A rule repository reads an immutable published knowledge release. A typed evaluator consumes calculation facts and returns applied/skipped rules, evidence, exceptions, conflicts and structured conclusions. Separate adapters implement Parāśari, KP and Praśna. Never execute arbitrary code stored in knowledge files.

### Knowledge service
Ingest Markdown/YAML/JSON from the repository; validate schemas, source provenance, rights and rule lifecycle. Publish immutable, checksummed releases. Runtime defaults to stable published rules; preview releases require explicit permission.

### AI service
Provider abstraction; retrieval filtered by workspace, permissions, locale and knowledge release. AI receives structured chart facts and evaluator evidence, not raw birth data by default. Validate returned citations against retrieved IDs. Record model, prompt version, token usage and cost. Never cache personalized results across tenants.

### Consumer SaaS
Account-scoped subscriptions, plans, entitlements, usage ledger, invoices and webhooks. Backend enforces all entitlements. Usage ledger is append-only and idempotent. The initial release is personal-account B2C; professional multi-tenant workspaces, team roles and astrologer CRM are deferred.

## Main data flow
1. Consumer submits profile and calculation settings.
2. API checks account ownership, consent, permissions and entitlements.
3. Persist immutable input snapshot and normalize time/location.
4. Calculation engine computes and stores result with provenance.
5. User asks a question on a supported topic and confirms its time and place.
6. Each supported system's evaluator loads the published knowledge release and its own calculation facts.
7. Persist each system's evidence and interpretation, then the consolidated prediction.
8. Optional AI explains the consolidated result and validates citations.
9. Report records calculation, evaluator and knowledge versions.

## Praśna flow
Capture question, category, confirmed timestamp/timezone and location. Generate chart using explicit method settings. Run Praśna-specific evaluator. Preserve original question and revisions.

## Suggested repository layout
- apps/web — Next.js
- apps/mobile — Expo
- services/api — FastAPI
- services/worker — background jobs
- packages/api-client — generated client
- packages/contracts — JSON schemas and API contracts
- packages/design-tokens — shared design tokens
- packages/i18n — locale resources and terminology
- domain/astronomy, domain/parashari, domain/kp, domain/prashna, domain/interpretation-core
- knowledge-base — preserve existing corpus as source of truth
- schemas and data — existing knowledge schemas/reference data
- migrations, infra, tests, documentation

## Deployment
Web deployment; API container; worker container; managed PostgreSQL with encrypted backups/PITR; object storage for reports; managed secrets; centralized logs/metrics/traces. Mobile apps call the same versioned API and never access the database directly.

## Security
Account ownership derived from authenticated identity. PostgreSQL RLS as defense in depth where applicable. Composite ownership constraints. Signed expiring object URLs. Rate limits by user/account/provider cost. Audit sensitive actions. PII redaction in logs. Verify webhook signatures and idempotency. Test restore procedures. Design the data model so professional workspaces can be added later without weakening personal-data isolation.

## Architecture decisions
- Modular monolith first for delivery speed and simpler transactions.
- Three independent interpretation engines to preserve tradition-specific rules, with a versioned consolidation step over their conclusions.
- Immutable knowledge releases for historical reproducibility.
- LLM is an explanation layer, not a calculation engine.
- Account-level privacy and ownership from day one; defer professional multi-tenancy until the B2C product has validated demand.
