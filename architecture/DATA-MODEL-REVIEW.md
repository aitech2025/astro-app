# Astro Data Model Review

**Reviewed:** 2026-12-27
**Scope:** the 21 tables in `services/api/app/db/models.py`, migration `0001`, the planned tables in [DATABASE-DESIGN.md](DATABASE-DESIGN.md), and the JSON schemas in `schemas/`
**Checked against:** the [consolidated prediction policy](../product/CONSOLIDATED-PREDICTION-POLICY.md) and the [core engine requirements](../product/CORE-PROCESSING-ENGINE-PRD.md)
**Method:** ran the migration and all 13 API tests on PostgreSQL 16, then tried to store, change and delete data that the documents say should be refused or allowed. "Tested" means the behaviour was seen on that database. "Read" means it comes from reading the code and documents.

## Verdict

**Keep the design, but repair it before adding tables or real user data.** The split between people, birth details, calculations, facts, rules and interpretations is right, and fits three separate systems. The migration runs, matches the models, and all tests pass.

The weak point is enforcement. The documents promise isolation between accounts, unchangeable history and reproducible results, but the database does not yet enforce any of them. The tables for questions and consolidated predictions, which the launch depends on, do not exist yet.

## What to keep

- A saved person is separate from their birth details, and a chart is separate from each calculation of it.
- Original local birth time, precision, timezone and daylight-saving choice are kept next to the converted UTC time. Unknown time stays empty.
- Each interpretation belongs to one system and records its evaluator version and knowledge release. This is what lets three systems stay independent.
- Rule evidence is its own table, so an answer can be traced to rules.
- Usage events have an idempotency key, so a retry is not counted twice.

## Fix before building further

Task numbers refer to [PROGRESS.md](../delivery/PROGRESS.md).

| # | Problem | Evidence | Fix | Task |
|---|---|---|---|---|
| 1 | **The next new table will break every new database.** Migration `0001` creates whatever the models contain today, not a fixed list. | Tested: added a `questions` table and its migration. An existing database upgraded; an empty one failed with "relation questions already exists". CI starts from an empty database, so it would fail too. | Rewrite `0001` as explicit operations that produce the same schema. Do this first. | M1.1 |
| 2 | **One account's records can point at another's.** | Tested: a calculation in workspace A was accepted on workspace B's chart. | Foreign keys on `(workspace_id, id)`, then row-level security as a second layer. | M1.2 |
| 3 | **Three systems can collide on one calculation.** A calculation is unique by workspace, `input_hash` and engine version. Nothing defines `input_hash` or says it includes settings, and the key omits the ephemeris version. | Tested: with the same `input_hash`, a KP calculation with different settings was refused after the Parāśari one. So was a new ephemeris version. | Replace it with a defined `request_hash` covering chart, normalized input, settings, engine, ephemeris and timezone-data versions. | M1.4 |
| 4 | **A failed or waiting calculation cannot be stored.** There is no status, and `result` is required. | Tested: refused. The engine design creates the run as "pending" first. | Add status, error code, start and finish times. Require `result` only when completed. | M1.4 |
| 5 | **Editing birth details destroys the old version.** The update endpoint overwrites the row. | Read. The requirements ask for an immutable input version. | Add `birth_profile_versions`; each calculation points to a version. | M1.3 |
| 6 | **Deletion does the wrong thing in both directions.** | Tested: deleting a person leaves their charts and calculations, which hold copies of birth details. It is refused if they have a report. Deleting a user is refused; deleting the workspace first works, but also erases all audit and subscription records. | Write the deletion policy, then one tested erasure routine. Personal data goes; the minimum billing and audit record stays without personal data, for a period set with legal advice. | M1.5 |
| 7 | **"Immutable" records can be changed.** | Tested: a finished calculation's result, a published knowledge release and a calculation profile were all overwritten. | Database triggers that refuse updates to completed or published rows. Changing settings creates a new profile version. | M1.6 |
| 8 | **Invalid values are accepted.** There are no check constraints at all. | Tested: latitude 999, precision "banana", and an "unknown" birth time stored as 12:00 were accepted by the database. | Checks for ranges, allowed values, and time against precision. | M1.7 |
| 9 | **The launch feature has no tables.** Questions, consolidated predictions and conversations are missing. Interpretations have no topic period, conclusion, abstention reason or limitations. | Read. | See [Tables to add](#tables-to-add). | M1.8, M1.9 |

## Fix before the feature that uses it

| # | Problem | Evidence | Fix | Task |
|---|---|---|---|---|
| 10 | **Rule files and the rule table disagree.** In the schema, conditions are a list of sentences, which code cannot evaluate, and version is text. In the table, conditions are an object and version is a number. | Read. | Agree one typed rule format, then generate or test both sides from it. | M4.1 |
| 11 | **No existing knowledge file passes its schema.** | Tested: 252 of 252 rules and 15 of 15 sources fail. The rules lack system, domain, statement, classification, status and sources. The sources use `languages` and `topics`, which the schema does not allow. | Fix the schemas or files, then check them in CI. Treat the 252 as research notes, not launch rules: none mentions a career or profession. | M4.2 |
| 12 | **A release does not list its rules.** Membership is implied by "valid from" and "valid to", but releases have no order. | Read. | Add `knowledge_release_rules`, frozen on publication. | M4.3 |
| 13 | **Evidence can cite the wrong rule.** | Tested: a draft KP rule with a non-existent version was accepted as evidence for a Parāśari interpretation. | Drop the separate version number and use the rule row, which is already one version. Require it to be in the pinned release and the same system. | M4.3 |
| 14 | **Rules and evidence do not link to source records.** Sources sit in unchecked JSON. | Read. | Add passage records with page or verse, and link rules to them. | M4.3 |
| 15 | **Chart facts lack provenance and can conflict.** They have no availability status, algorithm or settings. | Tested: two different Sun longitudes were accepted for one calculation. | One value per calculation, type, subject and attribute; add availability, algorithm and precision note. | M3.5 |
| 16 | **AI runs cannot record a failure or link to what they explained.** | Tested: a run without output was refused. | Add status and error, allow empty output, and link to the consolidated prediction. | M8.2 |
| 17 | **Under-18 and future birth dates are accepted.** | Tested: the API input check accepted births in 2020 and 2999. | Check age in the API. The database check can only cover impossible dates, because age changes. | M2.4 |
| 18 | **Every saved profile is labelled "self".** | Read. | Ask whose profile it is, and allow one "self" per account. | M2.4 |
| 19 | **Billing is incomplete.** There is no price, one-time purchase, invoice or webhook record, and features are stored in both `plans` and `entitlements`. | Tested: two active subscriptions for one account were accepted. | Add these tables, use `entitlements` only, and allow one live subscription per workspace. | M9.1 |
| 20 | **Reports attach to one system's interpretation.** | Read. | Link reports to the consolidated prediction. | M9.3 |

## Smaller points

- **Missing indexes:** 34 of 42 foreign keys have no index starting with that column. Add those used by real queries or deletes, starting with facts by calculation, evidence by interpretation, and birth details by person. (M1.7)
- **Hidden defaults:** calculation profiles silently default to Lahiri, whole-sign houses and true nodes. The requirements forbid hidden defaults, and KP and Praśna need their own choices. (M1.6)
- **Timezone data version** is not recorded, although a timezone-data update can change a historical conversion. (M1.4)
- **Decimal types:** `Numeric` columns are annotated as `float`, but SQLAlchemy returns `Decimal` by default. Correct the annotation before hashing results. (M3.5)
- **KP boundaries:** calculate them with exact fractions. Eight stored decimal places are enough for display, but not for deciding which side of a boundary a planet is on. (M6.1)
- **Document drift:** `DATABASE-DESIGN.md` lists tables that are neither built nor marked as planned, such as memberships, invitations, access grants, concepts and report templates. (M1.9)

## Tables to add

This is a proposal for M1.8 and M1.9, not a final schema. Every account-owned table also has `workspace_id` in its keys.

| Table | Main columns | Notes |
|---|---|---|
| `birth_profile_versions` | birth_profile_id, version_no, all birth inputs, utc_instant, tzdata_version | Never updated. `birth_profiles` keeps the current version. |
| `questions` | person_id, topic, locale, status, current_revision_id | The person may be empty: Praśna works without birth details. |
| `question_revisions` | question_id, revision_no, text, asked_local, timezone, dst_fold, asked_utc, coordinates, place_label, confirmed_at | An edit creates a revision. A changed time or place needs a new chart. |
| `consolidated_predictions` | person_id, question_revision_id, topic, period, status, agreement_label, outcome, shared_windows, policy_version | The planned version lacks the person and status. |
| `consolidated_prediction_members` | prediction_id, system, interpretation_id, conclusion, abstention_reason, time_windows | One row per system. Keep the planned nullable interpretation, so KP can abstain when there is no birth time. |
| `conversations`, `messages` | conversation_id, role, content, question_id, prediction_id | History is a launch feature. |
| `answer_feedback` | prediction_id, rating, comment | Usability evidence only. |
| `jobs` | kind, status, idempotency_key, attempts, error_code, resource | The API already promises a job for long operations. |

Changes to existing tables:

- `interpretations`: add topic period, conclusion, abstention reason, limitations and time windows. Make it unique by calculation, system, topic, period, evaluator version and release.
- `charts`: add `question_revision_id`. Require exactly one origin for natal and Praśna charts: birth details or a question.

### How one answer is stored

```mermaid
flowchart TD
  B[Birth profile version] --> P[Parāśari calculation]
  B --> K[KP calculation]
  Q[Question revision] --> R[Praśna calculation]
  P --> PI[Parāśari interpretation]
  K --> KI[KP interpretation]
  R --> RI[Praśna interpretation]
  PI --> C[Consolidated prediction: one member row per system]
  KI --> C
  RI --> C
  C --> A[AI explanation]
  C --> H[History and reports]
```

## Cautions for whoever builds this

- **Row-level security has no effect for superusers, and by default none for a table's owner.** The app must connect with a separate, limited role. The local and CI user `astro` is a superuser, so tests using it would pass without proving anything.
- **First sign-in creates the workspace**, so account creation needs its own narrow path before a workspace context exists.
- **Composite keys with "set null"** would also clear `workspace_id`. PostgreSQL 15 and later can name the single column to clear.
- **Rewriting `0001` is safe only if its result is identical.** Compare schema dumps before and after.

## Not covered

Query speed at realistic volume, encryption and backup settings, and legal retention periods were not assessed.
