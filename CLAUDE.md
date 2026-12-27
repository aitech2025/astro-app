# Astro: working instructions

Consumer astrology app: Next.js in `apps/web`, FastAPI and PostgreSQL in `services/api`.

## Start and end of every session

- **Start:** read `delivery/HANDOFF.md`, then the next task in `delivery/PROGRESS.md`. Follow "To resume".
- **End, or when asked to pause:** follow "To pause" in `delivery/HANDOFF.md`. Update both files in the same pull request as the work.
- "Resume", "continue" or "what's next" means: do the next task named in `delivery/HANDOFF.md`.

## Rules

- Branch from `working` and open pull requests into it. `main` is for releases.
- Calculate first, interpret second, explain last. AI never calculates positions, writes rules or decides an outcome.
- Keep Parāśari, KP and Praśna rules separate. Combine conclusions only, following `product/CONSOLIDATED-PREDICTION-POLICY.md`.
- Never invent a birth time. Unknown stays empty.
- Never show a probability, score or claim of accuracy.
- Use only rules with a cleared source and a named reviewer's approval. Draft rules may run only in internal previews, behind `ASTRO_ALLOW_DRAFT_RULES`. The KP book may be used for its method, in our own words with page references. Do not quote it or copy its text into rules, tests or prompts.
- Take the account from the verified token, never from the request. Keep birth details and questions out of logs.
- Every schema change needs an explicit migration that works on an empty and an existing database.
- Do not mark a task done without running its check.

## Checks

```bash
# Web, from the repository root
npm install && npm run typecheck:web && npm run build:web

# API
docker compose -f infra/docker-compose.yml up -d
cd services/api
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head && alembic check && pytest
```

Without Docker, use any PostgreSQL 16 server and set `ASTRO_DATABASE_URL`.

## Where things are

- Task list: `delivery/PROGRESS.md`
- Data model findings: `architecture/DATA-MODEL-REVIEW.md`
- What to build: `product/CORE-PROCESSING-ENGINE-PRD.md`
- How to build it: `architecture/CORE-PROCESSING-ENGINE-ARCHITECTURE.md`
