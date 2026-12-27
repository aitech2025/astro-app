# Astro API

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
docker compose -f ../../infra/docker-compose.yml up -d
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/api/v1/docs

## Authentication

Protected endpoints use OAuth 2.0/OIDC bearer access tokens. Configure:

- `ASTRO_AUTH_ISSUER`: exact issuer URL from provider discovery metadata.
- `ASTRO_AUTH_AUDIENCE`: API audience expected in the access token.
- `ASTRO_AUTH_JWKS_URL`: provider JWKS endpoint.

The API currently accepts RS256 JWTs with valid issuer, audience, expiry, issued-at and subject claims, plus a verified email claim. Configure the identity provider to issue these claims to the API audience. No local development identity header or client-supplied user ID is supported.

On the first authenticated request, Astro provisions a user and a personal workspace. If the email already belongs to another subject, account linking is deliberately rejected rather than guessed.

## Account endpoints

- `GET /api/v1/account/me` — authenticated account summary.
- `GET /api/v1/birth-profiles` — list birth profiles in the caller's personal workspace.
- `POST /api/v1/birth-profiles` — create the caller's own birth profile.
- `PATCH /api/v1/birth-profiles/{profile_id}` — replace editable fields on a profile in the caller's workspace.

All profile queries are scoped to the authenticated account's workspace. Do not add endpoints that accept a workspace ID as an authorization substitute.

## Birth-time behavior

- Unknown time is stored as null and never replaced with noon.
- Local date/time and IANA timezone are retained.
- Nonexistent local times during DST transitions are rejected.
- Ambiguous local times require `dst_fold=0` (first occurrence) or `dst_fold=1` (second occurrence).
- The resolved UTC instant is stored separately; it does not replace the original local input.

## Security work still required

Before production exposure, implement PostgreSQL RLS and composite tenant constraints, rate limiting, auth-provider integration tests, account recovery/linking workflow, audit coverage, secrets management, privacy retention/deletion workflows, and production CORS/origin configuration.
