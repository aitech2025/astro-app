# Astro Build Status

Updated: 2026-12-27
Branch: working
Status: Initial repository scaffold committed; not yet locally built or deployed.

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
- Database connection, ORM models and Alembic migrations.
- Birth-profile persistence and ownership enforcement.
- Location search/geocoding provider.
- Ephemeris integration and chart calculations.
- Parāśari, KP and Praśna evaluators.
- Knowledge release loader and approved rule evaluation.
- Ask Astro model/provider integration.
- Payments, entitlements, reports and notifications.
- CI pipeline, automated build verification and deployment.

## Immediate next engineering sequence

1. Install dependencies and run web typecheck/build plus API tests; fix all failures.
2. Add CI for web and API.
3. Implement PostgreSQL configuration, SQLAlchemy models and Alembic migrations for users, personal workspaces, consents, people and birth profiles.
4. Add authentication provider integration and derive account ownership from verified identity.
5. Implement authenticated birth-profile create/read/update APIs and profile UI.
6. Add place search and timezone confirmation.
7. Define calculation engine adapter and golden test-vector format before selecting a production ephemeris dependency.
8. Implement first reproducible chart-calculation vertical slice.

## Verification note

Files have been committed to GitHub, but no dependency installation, local test run, production build or deployment was executed during this pass. Treat the code as an initial scaffold until CI verifies it.
