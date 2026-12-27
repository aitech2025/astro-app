# Astro Consumer-First Implementation Roadmap

This is the high-level milestone view. The detailed execution plan, workstreams, exit gates and analytics are maintained in [DEVELOPMENT-PLAN.md](DEVELOPMENT-PLAN.md). Current tasks and build order are in [PROGRESS.md](PROGRESS.md). The consumer feature inventory is in [FEATURE-CATALOG.md](../product/FEATURE-CATALOG.md), and business scope is in [BUSINESS-REQUIREMENTS.md](../product/BUSINESS-REQUIREMENTS.md).

Planning baseline: two-week iterations. Estimates are sequencing guidance, not delivery commitments. The launch strategy is B2C freemium with a mass-market experience and premium subscription upsell. Hybrid experience: conversational AI plus structured predictions/reports. No astrologer marketplace or consultations in the initial release.

## Product delivery priorities
- P0: consumer onboarding, birth profile, trustworthy core calculations, one consolidated Parāśari, KP and Praśna prediction on a launch topic, Ask Astro, optional Astrology Details, saved history and basic subscription.
- P1: daily outlook, life timeline, premium reports, compatibility, richer language coverage and notification preferences.
- P2: voice interaction, family profiles, personalised timing tools and internationalisation.
- Deferred: astrologer marketplace, live consultations, professional CRM, team workspaces and social network.

## Phase 0 — Product and repository foundation
- Inspect existing app implementation and preserve knowledge corpus.
- Audit current product blueprint against consumer-first strategy.
- Establish monorepo/CI, architecture decisions, threat model and data classification.
- Define consumer journeys, analytics events, design tokens and API contracts.
Exit: reproducible setup, green CI, consumer MVP scope agreed, knowledge corpus intact.

## Phase 1 — Consumer identity, onboarding and profile
- Low-friction authentication and account recovery.
- Language selection and consent/disclaimer.
- Birth profile capture with unknown/approximate time support.
- Place search, coordinates, timezone and DST normalization.
- User-owned profiles, privacy settings and saved-history foundation.
- Responsive web shell and mobile-ready design system.
Exit: a new user can complete onboarding and safely create a validated birth profile.

## Phase 2 — Calculation foundation and first value
- Ephemeris adapter and licensed production calculation approach.
- Graha positions, Lagna, rāśi, bhāva/cusps, nakṣatra/pāda.
- D9, Vimśottarī, KP cusps and subdivisions, and the Praśna question chart.
- Consumer-friendly chart summary and accessible chart visualisation.
- Golden test vectors, result hashes, immutable settings and provenance.
Exit: deterministic, reproducible core chart; user receives first useful chart insight.

## Phase 3 — Prediction engine and knowledge governance
- Audit corpus for OCR, duplicates, editions, source and rights.
- Canonical source/concept/rule records and review lifecycle.
- Immutable knowledge release pipeline.
- Separate Parāśari, KP and Praśna evaluators, built in that order.
- One reviewed rule pack per system for the launch topic (proposed: career).
- Consolidation of the three conclusions under a versioned policy.
- Result schema with plain-language summary, time window, evidence and uncertainty.
Exit: every enabled prediction has approved rule provenance, tests and a reproducible result.

## Phase 4 — Consumer Ask Astro and Astrology Details
- Question classification, and confirmation of the question time and place.
- All three systems run for a supported question, giving one consolidated answer.
- Structured evidence retrieval and answer generation.
- Citation validation, abstention, language controls and safety boundaries.
- Optional Astrology Details panel exposing selected method, chart factors, rule/source references and calculation settings.
- Conversation history and user feedback.
Exit: end-to-end questions return useful, grounded answers; technical details are inspectable; unsupported questions abstain safely.

## Phase 5 — Retention and premium value
- Transit calculations, then daily/weekly/monthly predictions and personalised home.
- Life timeline and upcoming periods.
- Personal life, career and annual reports.
- Saved predictions and report library.
- Notification preferences and carefully rate-limited personalised reminders.
Exit: users have recurring reasons to return and clear premium value.

## Phase 6 — Compatibility and commerce
- Two-person profile and consent flow.
- Compatibility interpretation with balanced, non-deterministic language.
- Report purchase/subscription checkout in test mode.
- Plans, entitlements, AI credits, report credits and usage ledger.
- Verified billing webhooks, cancellation and export behavior.
Exit: paid consumer journey is testable end to end.

## Phase 7 — Localization, mobile and growth
- Hindi and Telugu critical journeys with human review.
- Expo mobile client against the shared API.
- Push notifications with opt-in and frequency controls.
- Shareable reports with revocable links.
- SEO-friendly public educational/horoscope pages without exposing private profile data.
- Referral and family-profile experiments.
Exit: web and mobile consumer journeys are coherent, localized and privacy-reviewed.

## Phase 8 — Beta hardening and launch
- Consumer usability testing across age, language and device groups.
- Web/mobile E2E, accessibility and performance.
- Security/privacy review and penetration testing.
- Backup/restore, billing reconciliation and incident drills.
- App store privacy disclosures and support process.
- Pilot cohort, feedback loops and conversion/retention experiments.
Exit: launch checklist signed; support, privacy, billing and data-rights workflows tested.

## First engineering epics
1. Existing repository audit, app status and CI.
2. Consumer onboarding and identity.
3. Birth profile, place search and timezone normalization.
4. Calculation contract and chart viewer.
5. Golden calculation tests and provenance.
6. Knowledge/source audit and immutable release pipeline.
7. Independent Parāśari/KP/Praśna evaluators and consolidation.
8. Consumer prediction API and structured result model.
9. Ask Astro orchestration, evidence retrieval and citation validation.
10. Astrology Details UI.
11. Prediction home, history and report generation.
12. Consumer subscriptions, entitlements and usage.
13. Hindi/Telugu localization and mobile client.

## Definition of done
Documented requirement/API; unit/integration/E2E tests; authorization/privacy tests; accessibility/localization review; logs/metrics/audit; failure states; calculation/rule provenance; reproducible prediction tests; updated docs/migrations; no secrets or unreviewed copyrighted dumps.

## Risks
- Corpus completeness/authority: approved rules only. KP and Praśna have no cleared source yet, and launch depends on both.
- Ephemeris licensing: legal review before production choice.
- Calculation disputes: explicit versioned settings and visible Astrology Details.
- Birth-time uncertainty: preserve precision and show limitations.
- AI hallucinations: structured evidence, citation validation and abstention.
- Translation drift: canonical concept IDs and human review.
- Cost escalation: credits, quotas, model routing and caching only for non-personal shared assets.
- Retention fatigue: user-controlled, useful notifications; no fear-based engagement.
- Privacy: protect birth data, relationship profiles and shared reports.

## Immediate next actions
1. Inspect current repository code before scaffolding or replacing working implementation.
2. Define the first-user onboarding and first-prediction journey.
3. Audit current calculation engine and knowledge corpus.
4. Build a narrow, validated prediction slice before expanding topic coverage.
5. Implement Ask Astro only after structured evaluator evidence is available.
6. Validate pricing and quotas with consumer interviews and usage data.
