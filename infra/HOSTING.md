# Hosting: private test

| Part | Where | Reached by |
|---|---|---|
| Web app (`apps/web`) | Vercel, Mumbai | People signed in to the owner's Vercel team |
| API (`services/api`) | Same Vercel deployment, as a private service | The web app only |
| Database | Supabase project `astro-app`, Mumbai | The API, signed in as `astro_app` |

`vercel.json` defines the two services (a Vercel beta feature). `.vercelignore` keeps the knowledge base out of the upload.

## Keep it private

- Deploy previews only, never production. On Vercel's free plan, access protection does not cover the production address.
- Keep Vercel Authentication on.
- Turn `ASTRO_ALLOW_DRAFT_RULES` off before anyone outside the team can open the app.

## Settings in Vercel (Preview only)

| Name | Value |
|---|---|
| `ASTRO_DATABASE_URL` | `postgresql+psycopg://astro_app.<project ref>:<password>@<session pooler host>:5432/postgres?sslmode=require` |
| `ASTRO_WEB_URL` | The fixed test address |
| `ASTRO_AUTH_ISSUER` | `https://accounts.google.com` |
| `ASTRO_AUTH_JWKS_URL` | `https://www.googleapis.com/oauth2/v3/certs` |
| `ASTRO_AUTH_CLIENT_ID`, `ASTRO_AUTH_AUDIENCE` | The Google client ID, in both |
| `ASTRO_AUTH_CLIENT_SECRET` | The Google client secret |
| `ASTRO_ALLOW_DRAFT_RULES` | `true` for the private test |

`ASTRO_API_ORIGIN` is set by Vercel. In Google, the redirect address is `<ASTRO_WEB_URL>/auth/callback`.

Use Supabase's session pooler: Vercel cannot reach the direct address, which is IPv6 only, and the transaction pooler does not support prepared statements.

## Change the database

1. Add an Alembic migration and test it as usual.
2. Run `alembic upgrade head` as the `postgres` user, or apply the output of `alembic upgrade <current>:head --sql`.
3. If it adds a table, turn on row-level security for it and run the last block of [app-role.sql](supabase/app-role.sql) again.

## Update the test site

Merging does not deploy. Change the database first, then create a Vercel deployment of `working` with the target `staging`. Never use `production`.
