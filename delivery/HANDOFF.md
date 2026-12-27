# Astro Handoff

This is the project's memory between work sessions. Read it first when resuming. Keep "Now" short and true: rewrite it each time instead of adding to it. Tasks and their status are in [PROGRESS.md](PROGRESS.md).

## Now

**Updated:** 2026-12-27
**State:** Planning. The plan, tracker and data model review are written. No application code has changed.
**In progress:** Nothing.
**Next task:** M1.1, rewrite migration `0001` as explicit operations. It needs no decision and must come before any other table change.
**Unfinished work:** None.

**Waiting on the owner**
1. M0.1: review and merge PR 4. The plan here assumes it.
2. M0.2: permission for the KP book. Until answered, do not use its text in rules, tests or prompts.
3. M0.3 and M0.5: confirm the launch topic and name a reviewer for each system.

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

## Things learned

- `0001` builds from the current models, so any new table breaks empty databases until M1.1 is done.
- The local and CI database user is a superuser. It bypasses row-level security, so isolation tests need a separate role.
- The 252 rules in the classical library are research notes. They do not fit the rule schema, and none mentions a career or profession.
- Parāśari and KP agreeing is not independent confirmation. Never show agreement as a probability.
- `main` is behind: it has the knowledge base but no app code. Branch from `working`.

## Session log

One line per session, newest first.

| Date | Done | Result |
|---|---|---|
| 2026-12-27 | Reviewed the data model on PostgreSQL 16; wrote the tracker and this file | Migration and 13 tests pass; 20 findings |
