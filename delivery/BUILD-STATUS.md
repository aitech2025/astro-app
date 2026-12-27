# Astro Build Status

Updated: 2026-12-27
Branch: working
Status: Web/API scaffold and initial consumer data model committed; not yet locally built, migrated or deployed.

## Completed in this foundation pass

- Next.js 15 / React 19 / TypeScript web workspace under apps/web.
- Tailwind-based visual foundation and responsive consumer navigation.
- Home, Predictions, Ask Astro, Compatibility and Profile placeholder routes.
- FastAPI service skeleton with health and API metadata endpoints.
- Pydantic birth-profile input contract.
- Birth-time precision validation: unknown time remains null; approximate time requires uncertainty.
- Timezone identifier validation using IANA zoneinfo.
- API schema tests for birth-time handling.
- Local PostgreSQL 16 Docker Compose definition.
- Domain boundary notes and updated root README.

## Not implemented yet

- Authentication, sessions and account provisioning.
- Authentication, verified-token middleware and account provisioning.
- Database-backed API endpoints and tenant ownership enforcement (ORM schema exists; RLS is pending).
- Location search/geocoding provider.
- Ephemeris integration and chart calculations.
- Parāśari, KP and Praśna evaluators.
- Knowledge release loader and approved rule evaluation.
- Ask Astro model/provider integration.
- Payment provider webhooks, invoice lifecycle and notifications.
- PostgreSQL RLS policies, composite tenant foreign keys and retention jobs.
- CI pipeline, automated build verification and deployment.

## Immediate next engineering sequence

1. Install dependencies and run web typecheck/build plus API tests; fix all failures.
2. Add CI for web and API.
3. Run Alembic migration and metadata tests against PostgreSQL; fix any schema/import issues.
4. Add verified authentication and derive account/workspace ownership server-side.
5. Implement authenticated birth-profile create/read/update APIs and profile UI.
6. Add place search plus DST-safe timezone normalization.
7. Add PostgreSQL RLS and composite workspace constraints before exposing multi-user data.
8. Define calculation engine adapter and golden test vectors, then implement the first reproducible chart-calculation vertical slice.

## Verification note

Files have been committed to GitHub, but no dependency installation, local test run, production build or deployment was executed during this pass. Treat the code as an initial scaffold until CI verifies it.


## Data model foundation added (2026-12-27)

- SQLAlchemy 2.x models for users, personal workspaces, consent, people, birth profiles, calculation profiles, charts, immutable calculation runs, chart facts, knowledge sources/rules/releases, interpretations/evidence, reports, plans, entitlements, subscriptions, usage events, AI runs and audit events.
- PostgreSQL/psycopg and Alembic dependencies, settings, session factory and migration environment.
- Initial bootstrap migration and metadata tests for core tables, calculation replay identity and usage idempotency.
- Data model implementation notes: `architecture/DATA-MODEL-IMPLEMENTATION.md`.
- Local database URL aligned with the Compose credentials.
- No tests or migrations have been executed in this environment. RLS and tenant-composite constraints are explicitly pending; do not treat ORM foreign keys as sufficient tenant isolation.
