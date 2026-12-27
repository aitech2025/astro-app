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

Protected endpoints use OIDC bearer tokens. The web app sends the ID token, because it always carries the email. Configure:

- `ASTRO_AUTH_ISSUER`: exact issuer URL from provider discovery metadata.
- `ASTRO_AUTH_AUDIENCE`: audience expected in the token. For the web app, this is its client ID.
- `ASTRO_AUTH_JWKS_URL`: provider JWKS endpoint.

The API currently accepts RS256 JWTs with valid issuer, audience, expiry, issued-at and subject claims, plus a verified email claim. Configure the identity provider to issue these claims to the API audience. No local development identity header or client-supplied user ID is supported.

On the first authenticated request, Astro provisions a user and a personal workspace. If the email already belongs to another subject, account linking is deliberately rejected rather than guessed.

## Account endpoints

- `GET /api/v1/account/me` — authenticated account summary.
- `GET /api/v1/birth-profiles` — list birth profiles in the caller's personal workspace.
- `POST /api/v1/birth-profiles` — create the caller's own birth profile.
- `PATCH /api/v1/birth-profiles/{profile_id}` — replace editable fields on a profile in the caller's workspace.
- `DELETE /api/v1/birth-profiles/{profile_id}` — delete the person, their birth details, readings and Vedic profiles.
- `POST /api/v1/birth-profiles/{profile_id}/readings` — calculate and save today's reading; asking again the same day returns the same one.
- `POST /api/v1/birth-profiles/{profile_id}/vedic-profile` — the person's current Vedic profile, recalculated only when something it depends on changed.
- `GET /api/v1/birth-profiles/{profile_id}/vedic-profiles` — every saved version.
- `GET /api/v1/vedic-profiles/{id}` and `GET /api/v1/vedic-profiles/{id}/dashas?path=Moon/Mercury` — one version, and the life periods inside a path.
- `GET /api/v1/vedic-profiles/{id}/transits` and `GET /api/v1/vedic-profiles/{id}/years/2026` — planets now, and the yearly chart, both worked out on request.
- `GET /api/v1/readings` and `GET /api/v1/readings/{reading_id}` — saved readings. They never change, even if the profile is edited.

All profile queries are scoped to the authenticated account's workspace. Do not add endpoints that accept a workspace ID as an authorization substitute.

## Prediction engine

Birth details go in; charts and a draft reading for career and money come out. Parāśari and KP each reach their own conclusion, and the engine combines the two. Praśna is listed as not answering yet.

| Stage | What it does | Code |
|---|---|---|
| 1. Input | Place, timezone and the range of possible birth times | `domains/places`, `astronomy/birth_time.py` |
| 2. Calculation | Planets, rising sign, houses, KP cusps and sub lords, life periods, movements | `astronomy` |
| 3. Rules | Checks each system's rule pack against its own chart | `rule_packs`, `interpretation/rules.py`, `evaluator.py` |
| 4. Systems | One module per system, each blind to the others | `interpretation/systems` |
| 5. Prediction | Combines conclusions, never rules, and finds shared periods | `interpretation/consolidation.py`, `engine.py` |
| 6. Report | Puts the stored result into plain words and adds nothing | `interpretation/report.py` |

The split follows a pattern that popular astrology services describe. [Co-Star](https://analyticsindiamag.com/ai-features/this-ai-powered-astrology-app-uses-data-from-nasa-to-write-your-horoscope/) calculates a chart first and then turns it into text. [A guide to AstroSage](https://miracuves.com/blog/what-is-astrosage-how-it-works/) warns that an AI must read positions from the calculation engine, not guess them. [RoxyAPI's KP guide](https://roxyapi.com/docs/guides/kp) lists the same KP outputs: Placidus cusps, sub lords and significators.

Try it without signing in. Nothing is saved:

```bash
python -m app.cli --name Asha --date 1990-01-01 --time 12:00 --place "Hyderabad, Telangana"
```

Leave out `--time` if it is not known. Add `--uncertainty 30` if it is only roughly known.

- `GET /api/v1/places?q=` — place search with coordinates and timezone.
- `POST /api/v1/predictions/preview` — same input as a birth profile; adults only; nothing is stored.

`ASTRO_ALLOW_DRAFT_RULES` is off by default. The API then returns the chart without predictions. Turn it on only for internal previews: no reviewer has approved the rules.

An uncertain or unknown time is never replaced with a guess. The engine tests every few minutes of the possible range, every minute for KP, and keeps only what holds throughout. KP needs a birth time and does not answer without one.

Code: `app/domains`. Rules: `app/rule_packs`. Planet positions are checked against Swiss Ephemeris reference charts in `tests/fixtures`.

Place data: [GeoNames](https://www.geonames.org), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), trimmed. Any screen that uses it must credit GeoNames.

## Vedic profile

The person's complete birth profile: identity, Panchanga, planets, houses, sixteen divisional charts, life periods, strengths, yogas and advanced factors. Choices, checks and gaps are in [VEDIC-PROFILE.md](../../architecture/VEDIC-PROFILE.md).

```bash
python -m app.cli --name Asha --date 1990-01-01 --time 12:00 --place "Hyderabad, Telangana" --vedic-profile
```

## Birth-time behavior

- Unknown time is stored as null and never replaced with noon.
- Local date/time and IANA timezone are retained.
- Nonexistent local times during DST transitions are rejected.
- Ambiguous local times require `dst_fold=0` (first occurrence) or `dst_fold=1` (second occurrence).
- The resolved UTC instant is stored separately; it does not replace the original local input.

## Security work still required

Before production exposure, implement PostgreSQL RLS and composite tenant constraints, rate limiting, auth-provider integration tests, account recovery/linking workflow, audit coverage, secrets management, privacy retention/deletion workflows, and production CORS/origin configuration.
