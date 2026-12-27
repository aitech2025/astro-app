# Astro

**Your life. Your questions. Your cosmic guidance.**

Astro is a consumer-first, mass-premium astrology platform. The default experience presents understandable personalised predictions and conversational guidance. Optional Astrology Details exposes the method and supporting evidence for users who want to explore further.

Astrology is a traditional belief and interpretive practice; predictive claims are not scientifically established. Astro does not provide medical diagnosis, legal advice, investment advice or guaranteed outcomes.

## Product direction

- B2C freemium with premium subscriptions and optional one-time reports.
- Hybrid experience: structured predictions/reports plus conversational Ask Astro.
- No astrologer marketplace or consultations in the initial product.
- Parāśari, KP and Praśna are evaluated independently, then consolidated into one prediction; consumers do not need to select a method.
- Responsive web first; mobile apps will use the same versioned API.
- Initial language architecture: English, Hindi and Telugu.

## Repository structure

- apps/web — Next.js consumer web application.
- services/api — FastAPI REST API.
- services/worker — planned asynchronous jobs.
- domain — planned calculation and interpretation modules.
- knowledge-base — governed source corpus and rules; preserve provenance and source rights.
- schemas, data — versioned contracts and reference data.
- infra — local infrastructure.
- product, architecture, api, ux, delivery — product and engineering specifications.

## Local development

Requires Node.js 20+.

```bash
npm install
npm run dev:web
```

Open http://localhost:3000.

API requires Python 3.11+.

```bash
cd services/api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

Health: http://localhost:8000/health  
OpenAPI docs: http://localhost:8000/api/v1/docs

Start local PostgreSQL:

```bash
docker compose -f infra/docker-compose.yml up -d
```

### Run the web app with sign-in

Copy `apps/web/.env.example` to `apps/web/.env.local` and fill in the sign-in provider's issuer, client ID and secret. Any OpenID Connect provider works if its ID tokens are signed with RS256 and carry a verified email. In the API, set `ASTRO_AUTH_AUDIENCE` to the same client ID. Without a provider, the pages say that sign-in is not set up.

### Hosting

See [infra/HOSTING.md](infra/HOSTING.md).

## Current implementation status

Initial foundation scaffold:
- Consumer web shell and navigation destinations.
- Responsive home, predictions, Ask Astro, compatibility and profile placeholders.
- FastAPI health and metadata endpoints.
- Local PostgreSQL container definition.
- Product, feature and development documentation.

The API can check sign-in tokens and save birth profiles, and the web app uses it for sign-in, birth details, saved readings and Vedic profiles with drawn charts. A first calculation and prediction engine runs in the API on the saved Vedic profile, with draft Parāśari and KP rules, and combines their conclusions into one summary. Praśna, AI answers, payments and paid reports are not yet implemented. Placeholder UI must not be presented as a real personalised prediction.

## Product and technical source of truth

- Product strategy: product/PRODUCT-STRATEGY.md
- Business requirements: product/BUSINESS-REQUIREMENTS.md
- PRD: product/PRODUCT-REQUIREMENTS.md
- Feature catalogue: product/FEATURE-CATALOG.md
- Consolidated prediction policy: product/CONSOLIDATED-PREDICTION-POLICY.md
- Core processing engine PRD: product/CORE-PROCESSING-ENGINE-PRD.md
- Core processing engine features: product/CORE-PROCESSING-ENGINE-FEATURES.md
- Core processing engine architecture: architecture/CORE-PROCESSING-ENGINE-ARCHITECTURE.md
- System architecture: architecture/SYSTEM-ARCHITECTURE.md
- Database design: architecture/DATABASE-DESIGN.md
- API specification: api/API-SPECIFICATION.md
- UX structure: ux/UX-STRUCTURE.md
- Resume work here: delivery/HANDOFF.md
- Task list and progress: delivery/PROGRESS.md
- Data model review: architecture/DATA-MODEL-REVIEW.md
- Development plan: delivery/DEVELOPMENT-PLAN.md
- Implementation roadmap: delivery/IMPLEMENTATION-ROADMAP.md

## Engineering principles

1. Inspect and preserve existing functionality before replacing it.
2. Separate astronomy calculations, traditional rule evaluation and AI narrative.
3. Keep Parāśari, KP and Praśna rule sets independent; consolidate conclusions, never rules.
4. Preserve birth-time precision, calculation settings, engine versions and result provenance.
5. AI explains structured evidence; it does not invent calculations or rules.
6. Only approved, source-traceable knowledge rules can power production predictions.
7. Protect birth data, apply account ownership checks and avoid PII in logs.
8. Review ephemeris and source-text licensing before production use.

## Branch policy

- main — stable release branch.
- working — active development branch.


## Account and birth-profile API

The API now includes provider-neutral OIDC bearer-token verification and authenticated endpoints:

- `GET /api/v1/account/me`
- `GET /api/v1/birth-profiles`
- `POST /api/v1/birth-profiles`
- `PATCH /api/v1/birth-profiles/{profile_id}`

Configure `ASTRO_AUTH_ISSUER`, `ASTRO_AUTH_AUDIENCE`, and `ASTRO_AUTH_JWKS_URL` in `services/api/.env`. See [API setup and security notes](services/api/README.md). No development identity header is enabled.
