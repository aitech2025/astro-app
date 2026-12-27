# Astro Handoff

This is the project's memory between work sessions. Read it first when resuming. Keep "Now" short and true: rewrite it each time instead of adding to it. Tasks and their status are in [PROGRESS.md](PROGRESS.md).

## Now

**Updated:** 2026-12-27
**State:** Two engines run in a row. The calculation engine makes the saved Vedic profile. The prediction engine reads that profile, asks each method separately, and writes one summary covering career, money, home life, learning and getting on with others. Users never see which methods were used; the stored reading keeps the evidence. The app is hosted as a private test on Vercel with a Supabase database ([hosting](../infra/HOSTING.md)).
**In progress:** Nothing half-finished. The web app was redesigned (M2.8); how the look works is in [UX-STRUCTURE.md](../ux/UX-STRUCTURE.md#in-the-web-app). Tasks marked `[~]` in PROGRESS.md say what each still needs.
**Next task:** once the owner supplies the Google client ID and adds its secret in Vercel, set the ID, redeploy and test saving a reading there (M2.1). Until then, M1.2 (keep accounts apart in the database itself), which is needed before real users.
**Hosted database:** has migration `0004` and the access rules for it ([steps](../infra/HOSTING.md)).
**Try it:** see "Run the web app" in the root README, and "Prediction engine" and "Vedic profile" in `services/api/README.md`.

**Waiting on the owner**
1. M0.5: name a Parāśari and a KP reviewer. The 128 and 11 draft rules, the settings and the way rules become a conclusion all need approval before real users see predictions. The Vedic profile's conventions and 28 yoga and dosha rules need it too (M3.10).
2. M0.2: whether the KP book's full text may stay in this public repository. Its method may be used.
3. M2.1: create the Google sign-in client. Before real people use it, M2.3 (consent notice) and M1.2 must also be done.
4. M0.3: confirm career as the launch topic. Money was added as a second draft topic because the same source covers it.

## To resume

1. Read "Now" above, then the next task in PROGRESS.md.
2. Fetch, and check that `working` and any open pull requests match "Now". If they differ, trust the repository and correct this file.
3. Run the checks in [CLAUDE.md](../CLAUDE.md) before changing anything.
4. Mark the task `[~]` and start.

## To pause

1. Commit and push the work, even if incomplete, on its own branch. Never leave it only on one machine.
2. Set the task's mark in PROGRESS.md and update the counts.
3. Rewrite "Now". For unfinished work, give the branch, what works, what fails with the exact error, and the next step.
4. Add any decision, lesson and one session line below.

## Decision log

Add new rows at the bottom. To change a decision, add a row that replaces it.

| Date | Decision | By | Where |
|---|---|---|---|
| 2026-12-27 | Use three systems and give one consolidated prediction | Owner | [Policy](../product/CONSOLIDATED-PREDICTION-POLICY.md) |
| 2026-12-27 | Build in the order Parāśari, KP, Praśna, then consolidation | Proposed in PR 4 | [Engine requirements](../product/CORE-PROCESSING-ENGINE-PRD.md) |
| 2026-12-27 | Career is the working launch topic | Proposed; owner to confirm | M0.3 |
| 2026-12-27 | Repair the data model before adding features | Proposed in the data model review | [Review](../architecture/DATA-MODEL-REVIEW.md) |
| 2026-12-27 | Build the core engine before the database repairs; it needs no database | Owner asked for the engine first | [Engine code](../services/api/app/domains) |
| 2026-12-27 | Use Skyfield with DE421 for planet positions | Engineering choice, no cost | [ADR-09](../architecture/ADR-09-EPHEMERIS.md) |
| 2026-12-27 | Draft rules run only when `ASTRO_ALLOW_DRAFT_RULES` is on, or in the command-line report | Engineering choice | [API notes](../services/api/README.md) |
| 2026-12-27 | The KP book may be used. Rules are in our own words with page references and quote nothing | Owner confirmed access; wording rule is an engineering choice | [KP rules](../services/api/app/rule_packs/kp-astrology-for-beginners.json) |
| 2026-12-27 | Cast KP cusps with Placidus, Krishnamurti ayanamsha and geocentric latitude, as the book does | Engineering choice; reviewer to confirm | [KP module](../services/api/app/domains/interpretation/systems/kp.py) |
| 2026-12-27 | Save each reading as one unchangeable record with its own copy of the birth details. Split it into the calculation and interpretation tables only when something needs to query them | Engineering choice | [Model](../services/api/app/db/models.py) |
| 2026-12-27 | Sign in through any OpenID Connect provider. The web server keeps the token in a cookie that scripts cannot read, and passes requests to the API | Engineering choice; owner picks the provider | [Sign-in code](../apps/web/src/lib/oidc.ts) |
| 2026-12-27 | Host the private test on one Vercel project (web app, with the API reachable only from it) and Supabase Postgres in Mumbai. Preview deployments only, because on the free plan a production address is public | Owner asked for Vercel and Supabase; layout is an engineering choice | [Hosting](../infra/HOSTING.md) |
| 2026-12-27 | Leave out source statements on health, death, children, caste, sexuality and appearance | Engineering choice; reviewer to confirm | Rule pack note |
| 2026-12-27 | Make the Vedic profile one saved, unchangeable record that other features read. Any change to birth details, settings or engine adds a new version | Owner's specification | [Vedic profile](../architecture/VEDIC-PROFILE.md) |
| 2026-12-27 | Follow Parashara for charts, dignity and Shadbala in the profile. Ashtakavarga stays on Brihat Jataka, like the prediction engine | Engineering choice; reviewer to confirm | [Conventions](../architecture/VEDIC-PROFILE.md#conventions) |
| 2026-12-27 | Give varna by Moon sign only, leave out the star-based caste grouping, and withhold gemstones | Engineering choice; reviewer to confirm | [Conventions](../architecture/VEDIC-PROFILE.md#conventions) |
| 2026-12-27 | Do not show users which methods Astro uses. Names, rules, sources and KP tables stay in the stored data and the reviewer's report (`--evidence`); the API leaves them out | Owner asked; hiding the KP section of the Vedic profile is our reading of it | [Summary](../services/api/app/domains/interpretation/summary.py), [Policy 0.2](../product/CONSOLIDATED-PREDICTION-POLICY.md) |
| 2026-12-27 | The prediction engine calculates nothing. It reads the charts for every possible birth moment from the saved profile | Owner asked for predictions to use the calculation engine's data | [Engine](../services/api/app/domains/interpretation/engine.py) |
| 2026-12-27 | Predict home life, learning and getting on with others too, from Brihat Jataka 20 only. Statements on health, children, death and relationships stay out | Engineering choice; reviewer to confirm | [Rules](../services/api/app/rule_packs/parashari-brihat-jataka.json) |
| 2026-12-27 | Add what a commercial report had and ours lacked, except its predictions, remedies and untraceable lucky lists. Outer planets, Western aspects, KP and Lal Kitab stay in their own sections | Owner asked for the additions; the limits are an engineering choice | [Not included](../architecture/VEDIC-PROFILE.md#not-included) |

## Things learned

- `0001` now lists its own operations and gives the same schema as before. Add tables only in new migrations.
- The local and CI database user is a superuser. It bypasses row-level security, so isolation tests need a separate role.
- The 252 rules in the classical library are research notes. They do not fit the rule schema, and none mentions a career or profession.
- Parāśari and KP agreeing is not independent confirmation. Never show agreement as a probability.
- `main` is behind: it has the knowledge base but no app code. Branch from `working`.
- Before 1972, treat clock time as UT1. Letting Skyfield read it as modern UTC moved the rising degree by several arcminutes.
- The scan of Brihat Jataka loses the distance at which a retrograde Venus is too close to the Sun. The code uses the usual 8 degrees; check a printed copy.
- Brihat Jataka gives no strength for a planet in a neutral sign, so the report leaves it ungraded.

- The KP book's two worked tables of significators are not fully consistent about Rahu and Ketu. The code matches every entry except one in the first table (Saturn, sub column) and the star column for Saturn, Rahu and Ketu in the second. `tests/test_kp.py` says why; a KP reviewer should decide.
- The KP book also counts planets joined with or aspecting a node, but gives no distance, so the code leaves this out.
- PyJHora is a useful comparison but not an answer key: it does not wrap angles past 180° in two strengths and differs on hora lords. Keep it out of the app; its licence is AGPL.
- Comparing one chart with a commercial report found two mistakes that PyJHora had not: the Sun's ayana strength was not doubled, and equal lords of Scorpio or Aquarius were settled by degree instead of the longer count.
- Python 3.12 changed how `sum` rounds. The profile rounds before hashing so versions agree.
- Do not add a `loading.tsx` (Next 15.5). With one, moving between the Vedic profile's views did nothing about 4 times in 10 in a production build, although the reply had arrived. Without it, all 18 tries worked. Links show their own waiting mark (`link-pending.tsx`). On a slow connection the longest views sometimes log React error 418 on first load, because React starts before all the HTML has arrived. They then redraw themselves and work.
- KP often gives a cautious answer because one retrograde planet withholds the promise (vol. 3, PDF p. 317). Ask the reviewer if that is meant so strictly for birth charts.

## Session log

One line per session, newest first.

| Date | Done | Result |
|---|---|---|
| 2026-12-27 | Made the prediction engine read the saved profile; added one summary, three areas and 33 rules; removed method names from the app and API | 271 tests pass; career and money conclusions are the same as before for 48 invented births; journey and seven profile views passed in Chromium |
| 2026-12-27 | Redesigned the web app and added motion (M2.8) | Type check and build pass; the journey from home page to reading passed in Chromium with a stand-in sign-in provider |
| 2026-12-27 | Added Sade Sati, Yogini Dasha, house strength, yearly chart, transits, KP and other tables (engine 0.2.0); built the Vedic profile pages with drawn charts | 259 API tests pass; seven views checked in Chromium at phone and desktop widths for exact, approximate and unknown birth times |
| 2026-12-27 | Compared a profile with a commercial report; fixed the Sun's Shadbala and a tie in Chara Dasha (engine 0.1.1) | 248 tests pass; every remaining difference in that chart has a known cause |
| 2026-12-27 | Built the Vedic profile engine, its storage and API | 243 tests pass; 60 invented births compared with Swiss Ephemeris and PyJHora |
| 2026-12-27 | Set up private hosting on Vercel and Supabase; added migration `0003` | 158 tests pass as the limited database user; the hosted database accepts that user and refuses schema changes. Sign-in and saving are untested there |
| 2026-12-27 | Fixed migration `0001`; added saved readings, sign-in, the birth details page and the reading page | 158 API tests pass; the full journey passed in Chromium with a stand-in sign-in provider. That browser script is not in the repository (M2.7) |
| 2026-12-27 | Added KP, planet movements and one module per system | 144 tests pass; KP cusps match Swiss Ephemeris within 6 arcseconds |
| 2026-12-27 | Built the first calculation and prediction engine | 122 tests pass; positions match Swiss Ephemeris within 6 arcseconds |
| 2026-12-27 | Reviewed the data model on PostgreSQL 16; wrote the tracker and this file | Migration and 13 tests pass; 20 findings |
