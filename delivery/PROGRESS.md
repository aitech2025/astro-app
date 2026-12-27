# Astro Development Progress

This is the task list and the only record of what is done. For where work stopped and what to do next, read [HANDOFF.md](HANDOFF.md). For the reasons behind the phases, read [DEVELOPMENT-PLAN.md](DEVELOPMENT-PLAN.md).

**Last updated:** 2026-12-27

## How to use it

- `[ ]` not started · `[~]` in progress · `[x]` done · `[!]` blocked, with the reason
- One task is one pull request, or less. Split any task that will not fit.
- Tick a task only when its "Done when" is met and checked. Add the pull request number.
- Update the overview counts in the same commit.
- Do not reuse or renumber task IDs. Add new ones at the end of a milestone.
- **Owner** marks a step only the product owner can take.

## Overview

| Milestone | Result | Needs | Done |
|---|---|---|---|
| Foundation | Existing scaffold | None | 6 of 6 |
| M0 | Decisions and rights | None | 2 of 8 |
| M1 | Repaired data model | M1.1 first | 1 of 9 |
| M2 | A person can sign up and save birth details | M1 | 1 of 8 |
| M3 | A tested birth chart | M1, M0.4 | 7 of 11 |
| M4 | A published set of approved rules | M1, M0.5, M0.6 | 0 of 6 |
| M5 | Parāśari conclusion | M3, M4 | 3 of 5 |
| M6 | KP conclusion | M5, M0.7 | 1 of 4 |
| M7 | Praśna conclusion | M5, M0.8 | 0 of 4 |
| M8 | One consolidated answer, explained | M2, M6, M7 | 0 of 7 |
| M9 | Paid plan and one report | M8 | 0 of 4 |
| M10 | Closed beta, then launch | M9 | 0 of 6 |

M2, M3 and M4 can run in parallel. So can M6 and M7. The rights and reviewer tasks in M0 take the longest and hold up M4, M6 and M7, so start them first.

## Foundation (already built)

- [x] F.1 Web app shell with placeholder pages
- [x] F.2 API service with health check
- [x] F.3 Sign-in token checks; first sign-in creates an account and workspace
- [x] F.4 Create, list and update birth profiles, with daylight-saving handling
- [x] F.5 First database schema of 21 tables
- [x] F.6 CI builds the web app, runs the migration and runs 13 API tests; passing

## M0: Decisions and rights

- [x] M0.1 **Owner:** review and merge [PR 4](https://github.com/aitech2025/astro-app/pull/4). Done when: merged into `working`.
- [~] M0.2 **Owner:** confirm permission to use the KP book, or make the repository private. Done when: the answer is in the decision log. The owner confirmed access to use it. Still open: whether the full text may stay in a public repository.
- [ ] M0.3 **Owner:** confirm career as the launch topic. Done when: logged. Until then, build on career as the working assumption.
- [x] M0.4 Compare ephemeris options on accuracy, dates covered and licence, and recommend one. **Owner** approves any cost. Done when: a decision record is committed. See [ADR-09](../architecture/ADR-09-EPHEMERIS.md).
- [ ] M0.5 **Owner:** name a reviewer for each system. Done when: three names are logged.
- [~] M0.6 Clear a Parāśari source for career and for Vimśottarī timing. Done when: edition, rights and passages are in the source register. Career rules use Brihat Jataka chapters 10, 13, 17 and 20. A Vimśottarī source is still missing.
- [~] M0.7 Clear a KP source: written permission, or original rules by an expert. Done when: as M0.6. The owner allows use; rights for commercial use are not reviewed.
- [ ] M0.8 Choose the Praśna tradition and clear a source. Done when: as M0.6.

## M1: Data model repairs

Findings and evidence: [DATA-MODEL-REVIEW.md](../architecture/DATA-MODEL-REVIEW.md).

- [x] M1.1 Rewrite migration `0001` as explicit operations. Done when: schema dumps before and after match, and CI upgrades an empty database and finds no model differences.
- [ ] M1.2 Add workspace-scoped foreign keys and row-level security with a limited app role. Done when: tests using that role cannot read, write or link another account's records.
- [~] M1.3 Add birth profile versions. Done when: an edit creates a version and old calculations keep theirs. Each reading keeps its own copy of the birth details; there is no separate version list.
- [~] M1.4 Add calculation status, errors and a defined `request_hash`. Done when: three systems can calculate the same birth, retries reuse one run, and failures are stored. Finished readings are saved in one `readings` table and retries reuse them; the older calculation tables are unchanged.
- [~] M1.5 Write the deletion policy and build erasure. Done when: a test finds no birth details left after deleting a person or an account. **Owner** gets legal advice on retention. Deleting a person removes their birth details and readings; deleting an account is not built.
- [ ] M1.6 Protect finished calculations, published releases and calculation profiles from changes; remove hidden defaults. Done when: update attempts fail in tests.
- [ ] M1.7 Add value checks and the needed indexes. Done when: every invalid example in the review is refused.
- [ ] M1.8 Add questions, revisions, consolidated predictions and members, and extend interpretations and charts. Done when: a stored three-system example, including one abstention, can be read back.
- [ ] M1.9 Add conversations, messages, feedback and jobs, then update the database and API documents to match. Done when: every documented table is either built or marked planned.

## M2: Sign-up and birth details

- [~] M2.1 Choose and connect a sign-in provider. **Owner** creates the account. Done when: a person can sign in and out in the web app. The web app works with any standard provider and was tested with a stand-in; a real one is not chosen.
- [~] M2.2 Choose a place search provider and connect it. Done when: a place returns coordinates and timezone, with a clear failure state. Built and used by the birth details page. Offline, so no provider or cost; the owner has not confirmed the choice.
- [ ] M2.3 Build onboarding: language, notice and consent. Done when: consent is stored with its notice version and can be withdrawn.
- [~] M2.4 Build the birth details screen, with adults-only and future-date checks and whose profile it is. Done when: exact, approximate, unknown, ambiguous and under-18 cases are tested. Built. Each case was tried in a browser or an API test, but the browser script is not in the repository (M2.7).
- [~] M2.5 Confirm the resolved place and time before saving. Done when: the person sees and accepts both. The chosen place and its timezone are shown before saving; the converted time is not.
- [ ] M2.6 Build privacy settings with export and deletion. Done when: both work from the web app.
- [ ] M2.7 Add end-to-end tests for this journey. Done when: they run in CI.
- [x] M2.8 Redesign the web app: shared look, motion, birth dial and sky ring. Done when: every page works on a phone and a computer, by keyboard, and with reduced motion. Tried in Chromium only.

## M3: Birth chart

- [ ] M3.1 Define the calculation request, result and settings contracts. Done when: schemas and contract tests are merged.
- [~] M3.2 Collect reference charts from independent sources, with tolerances. Done when: a reviewer accepts them. Do this before M3.3. Ten Swiss Ephemeris charts are in the tests; a reviewer has not accepted them.
- [x] M3.3 Build the ephemeris adapter and planet positions. Done when: reference charts pass.
- [x] M3.4 Add ascendant, signs, houses, nakṣatra and pāda. Done when: reference and boundary tests pass, and unknown time gives no ascendant.
- [ ] M3.5 Store chart facts with availability and provenance. Done when: conflicting facts are refused and equal inputs give equal hashes.
- [x] M3.6 Add D9. Done when: reference charts pass. Matches PyJHora; the profile adds the other fourteen charts.
- [x] M3.7 Add Vimśottarī periods. Done when: reference dates and boundaries pass. Start dates match PyJHora within 5 days.
- [x] M3.8 Add the calculation API and a simple chart page. Done when: a saved profile shows its real chart.
- [x] M3.9 Build the complete Vedic profile: identity, Panchanga, planets, houses, sixteen charts, life periods, strengths, yogas and advanced factors, saved by version. Done when: reference values pass, unknown time invents nothing, and old versions stay unchanged. See [VEDIC-PROFILE.md](../architecture/VEDIC-PROFILE.md).
- [ ] M3.10 Approve the profile's conventions and yoga rules. **Owner** names the reviewer (M0.5). Done when: the reviewer signs off each row and rule, and "general practice" rules have a cleared source.
- [x] M3.11 Build the profile pages: identity, Kundli, Dasha, planets, advanced and calculation details. Done when: a saved profile can be read on a phone, including one with no birth time.

## M4: Approved rules

- [ ] M4.1 Define one typed rule format with allowed operators. Done when: the file schema and table are tested against each other.
- [ ] M4.2 Make source and rule files pass validation, and check it in CI. Done when: an invalid file fails CI.
- [ ] M4.3 Add release membership, source passages and strict evidence links. Done when: draft, wrong-system and out-of-release rules are refused.
- [ ] M4.4 Build the review steps from draft to published. Done when: skipped steps are refused and approvals are recorded.
- [ ] M4.5 Build releases that cannot change. Done when: a checksum confirms contents and edits fail.
- [~] M4.6 Write and approve the Parāśari career rules. Done when: the named reviewer approves rules, positive and negative examples, and how they become a conclusion. 128 draft rules written for career, money, home life, learning, getting on with others, and character.

## M5: Parāśari

- [x] M5.1 Define the evaluator contract. Done when: contract tests pass.
- [x] M5.2 Build the condition checker. Done when: unknown operators and facts are refused.
- [~] M5.3 Build the Parāśari evaluator with evidence, exceptions and abstention. Done when: approved examples pass. Works with draft rules.
- [x] M5.4 Build the prediction result. Done when: every factor links to evidence and the same input gives the same result.
- [~] M5.5 Add an internal view of one Parāśari prediction. Done when: a reviewer can trace it to its sources. Command-line report only (`--evidence`).

## M6: KP

- [x] M6.1 Add cusps and the 249 subdivisions. Done when: exact boundary tests pass.
- [~] M6.2 Add KP reference charts and significators. Done when: the reviewer accepts them. Ten Swiss Ephemeris charts and two worked tables from the book are in the tests.
- [~] M6.3 Write and approve the KP career rules. Done when: as M4.6, for KP. 11 draft rules written for career and money.
- [~] M6.4 Build the KP evaluator. Done when: approved examples pass, and it abstains without a birth time. Works with draft rules and abstains as required.

## M7: Praśna

- [ ] M7.1 Build question capture with confirmed time and place. Done when: edits create revisions and server time is never assumed.
- [ ] M7.2 Add question charts. Done when: reviewed reference charts pass.
- [ ] M7.3 Write and approve the Praśna career rules. Done when: as M4.6, for Praśna.
- [ ] M7.4 Build the Praśna evaluator. Done when: approved examples pass, and it works without birth details.

## M8: One consolidated answer

- [~] M8.1 Build consolidation. Done when: all 64 cases pass, and order or one failure does not change the others. The policy needs reviewer approval first. All 64 cases pass; the policy is not approved.
- [ ] M8.2 Add the AI explanation with citation checks. Done when: invented citations, hidden disagreement and probabilities are refused, and an outage still shows the prediction.
- [ ] M8.3 Add question classification and declining. Done when: unsupported and high-stakes questions are declined in tests.
- [ ] M8.4 Build Ask Astro. Done when: a career question gives one consolidated answer end to end.
- [~] M8.5 Build the evidence view for reviewers. Done when: each system's conclusion, settings and sources are shown, including why one abstained. The owner decided that users do not see this. Command-line report only; the stored reading has it all.
- [~] M8.6 Add history, saving and feedback. Done when: past answers stay unchanged after a new release. Saving and history work; feedback does not exist.
- [ ] M8.7 Add logs, cost and failure tracking without personal data. Done when: a test finds none in the logs.

## M9: Paid plan and report

- [ ] M9.1 Add prices, purchases, invoices and webhook records. Done when: duplicate webhooks have no effect and two live subscriptions are refused.
- [ ] M9.2 Connect a payment provider in test mode. **Owner** creates the account. Done when: buy, renew, fail, cancel and refund pass.
- [ ] M9.3 Build one paid report from a stored prediction. Done when: web and PDF versions match it.
- [ ] M9.4 Enforce plan limits on the server and show usage. Done when: limits cannot be bypassed through the API.

## M10: Beta and launch

- [~] M10.1 Set up hosting, secrets, backups and monitoring. Done when: a restore has been rehearsed. A private test is hosted; backups and monitoring are not set up.
- [ ] M10.2 Complete a security and privacy review. Done when: no critical finding is open.
- [ ] M10.3 Complete accessibility and performance checks. Done when: the gates in the development plan pass.
- [ ] M10.4 Review wording and pilot Hindi and Telugu text with people. Done when: reviewers sign off.
- [ ] M10.5 Run a closed beta. Done when: agreed blockers are fixed.
- [ ] M10.6 **Owner:** approve the launch. Done when: the launch checklist is signed.

## After launch

Break these into tasks when M10 is near: transits and daily outlook, more topics, life timeline, compatibility, full Hindi and Telugu, notifications, mobile apps, KP horary.

## How this maps to the other plans

The two older documents number their phases differently. If the order differs, this file is the one to follow.

| Here | [Development plan](DEVELOPMENT-PLAN.md) | [Roadmap](IMPLEMENTATION-ROADMAP.md) | [Engine epics](../product/CORE-PROCESSING-ENGINE-FEATURES.md) |
|---|---|---|---|
| M0, M1 | Phase 0 | Phase 0 | E0 |
| M2 | Phase 1 | Phase 1 | E0 (inputs) |
| M3 | Phase 2 | Phase 2 | E0, E1 |
| M4, M5 | Phase 3 | Phase 3 | E2, E3 |
| M6, M7 | Phases 2 and 3 | Phases 2 and 3 | E4, E5 |
| M8 | Phases 3 and 4 | Phases 3 and 4 | E6 |
| M9 | Phase 5 | Phases 5 and 6 | None |
| M10 | Phase 8 | Phase 8 | None |
| After launch | Phases 6 and 7 | Phases 5 to 7 | E7, E8 |
