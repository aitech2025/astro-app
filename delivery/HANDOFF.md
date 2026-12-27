# Astro Handoff

This is the project's memory between work sessions. Read it first when resuming. Keep "Now" short and true: rewrite it each time instead of adding to it. Tasks and their status are in [PROGRESS.md](PROGRESS.md).

## Now

**Updated:** 2026-12-27
**State:** The first engine works from birth details to a draft Parāśari reading. It does not save anything, and the web app does not use it yet.
**In progress:** Nothing half-finished. Tasks marked `[~]` in PROGRESS.md say what each still needs.
**Next task:** M1.1, rewrite migration `0001`, then M1.4 so that calculations can be saved.
**Try it:** see "Prediction engine" in `services/api/README.md`.

**Waiting on the owner**
1. M0.5: name a Parāśari reviewer. The 95 draft rules, the settings and the way rules become a conclusion all need approval before real users see predictions.
2. M0.2: permission for the KP book. Until answered, do not use its text in rules, tests or prompts.
3. M0.3: confirm career as the launch topic. Money was added as a second draft topic because the same source covers it.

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
| 2026-12-27 | Leave out source statements on health, death, children, caste, sexuality and appearance | Engineering choice; reviewer to confirm | Rule pack note |

## Things learned

- `0001` builds from the current models, so any new table breaks empty databases until M1.1 is done.
- The local and CI database user is a superuser. It bypasses row-level security, so isolation tests need a separate role.
- The 252 rules in the classical library are research notes. They do not fit the rule schema, and none mentions a career or profession.
- Parāśari and KP agreeing is not independent confirmation. Never show agreement as a probability.
- `main` is behind: it has the knowledge base but no app code. Branch from `working`.
- Before 1972, treat clock time as UT1. Letting Skyfield read it as modern UTC moved the rising degree by several arcminutes.
- The scan of Brihat Jataka loses the distance at which a retrograde Venus is too close to the Sun. The code uses the usual 8 degrees; check a printed copy.
- Brihat Jataka gives no strength for a planet in a neutral sign, so the report leaves it ungraded.

## Session log

One line per session, newest first.

| Date | Done | Result |
|---|---|---|
| 2026-12-27 | Built the first calculation and prediction engine | 122 tests pass; positions match Swiss Ephemeris within 6 arcseconds |
| 2026-12-27 | Reviewed the data model on PostgreSQL 16; wrote the tracker and this file | Migration and 13 tests pass; 20 findings |
