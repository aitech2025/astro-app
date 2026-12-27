# Astro Consumer B2C Development Plan

Status: Phase strategy and exit gates. Tasks and progress are in [PROGRESS.md](PROGRESS.md); to resume work, start with [HANDOFF.md](HANDOFF.md).
Planning cadence: two-week iterations
Product direction: mass-premium B2C; hybrid predictions and AI conversation; no consultations.

## 1. Delivery objective

Launch a reliable consumer web product that can acquire a new user, capture a birth profile responsibly, deliver a useful personalised prediction, answer a supported question with traceable evidence, let the user inspect optional Astrology Details, and convert to a paid plan/report.

Do not attempt broad feature parity with every incumbent feature at launch. Ship a narrow, high-quality end-to-end experience and expand from measured user behaviour.

## 2. Delivery principles

1. Audit existing implementation before replacing or scaffolding code.
2. Preserve the knowledge base and existing calculation work.
3. Build deterministic calculation and evaluator evidence before AI narrative.
4. Release topic predictions only when their rule packs are approved and tested.
5. Build web-first against stable APIs; mobile consumes the same API later.
6. Evaluate Parāśari, KP and Praśna independently, then consolidate their conclusions into one prediction.
7. No consultation marketplace or professional workflows in this roadmap.
8. Use feature flags and staged cohorts for experimental prediction categories and pricing.

## 3. Phased plan

### Phase 0 — Repository and product audit (1 iteration)
**Work**
- Inspect current branches, app structure, deployed state, tests, CI and unfinished modules.
- Map implemented capabilities against BRD, PRD, API, UX and knowledge governance.
- Identify reusable code and technical debt; do not rewrite functioning modules without evidence.
- Confirm calculation library/ephemeris licensing, timezone/place provider and payment-provider constraints.
- Create architecture decision records for unresolved choices.
**Deliverables**
- Code and feature audit.
- Gap register with P0/P1/P2 classification.
- Baseline build/test/deploy pipeline.
**Exit gate**
- Existing implementation is understood; no duplicate foundation work is started.

### Phase 1 — Consumer foundation and activation (2 iterations)
**Work**
- Responsive web shell and design system.
- Authentication, account recovery and personal account provisioning.
- Language selection, disclaimer, consent and privacy settings.
- Birth profile capture: date, time precision, place, coordinates and IANA timezone.
- Place/timezone resolution and DST-safe normalization.
- Unknown/approximate time handling and profile confirmation.
- First-run analytics and onboarding funnel.
**Deliverables**
- Signup, onboarding and profile journeys.
- Personalised first-insight placeholder backed by a validated calculation slice, not static fabricated claims.
**Exit gate**
- User can safely create/edit a profile and complete onboarding; privacy and ownership tests pass.

### Phase 2 — Calculation and chart foundation (2–3 iterations)
**Work**
- Licensed ephemeris adapter and explicit calculation settings.
- Core chart facts: planetary positions, ascendant where time supports it, signs, houses/cusps, nakṣatra/pāda.
- Parāśari calculations for the launch topic, including D9 and Vimśottarī.
- KP cusp/sub-lord and subdivision calculations with exact algorithmic boundaries.
- Praśna chart from the confirmed question time and place.
- Immutable calculation snapshots, engine versions, warnings and hashes.
- Golden test vectors and independent verification.
**Deliverables**
- Calculation API and consumer chart summary.
- Internal calculation diagnostics.
**Exit gate**
- Identical inputs/settings/versions reproduce identical results; unsupported precision is surfaced rather than guessed.

### Phase 3 — Knowledge governance, three evaluators and consolidation (4–6 iterations; planning guess)
**Work**
- Audit corpus sources, editions, page/verse references, rights and duplicate/OCR issues.
- Clear a rule source for each system; begin this in Phase 0.
- Define one approved rule pack per system for the launch topic (proposed: career).
- Implement rule lifecycle and immutable knowledge releases.
- Implement the Parāśari, then KP, then Praśna evaluators.
- Implement consolidation from the [consolidated prediction policy](../product/CONSOLIDATED-PREDICTION-POLICY.md).
- Structured prediction contract: summary, topic, time window, evidence, limitations and method metadata.
- Expert review and golden case regression suite.
**Deliverables**
- Versioned evaluator service.
- Three approved rule packs and one consolidated prediction.
- Prediction API and prediction result persistence.
**Exit gate**
- Every enabled prediction has traceable approved rules and tests; unsupported topics remain disabled.

### Phase 4 — Consumer experience and Ask Astro (2 iterations)
**Work**
- Home screen.
- Predictions hub and topic detail screens.
- Ask Astro conversation UI, suggested questions and follow-up context.
- Question classification and method/workflow selection.
- AI explanation service using structured evidence only.
- Citation/evidence validation, abstention and safe response policies.
- Contextual Astrology Details panel.
- Saved predictions, chat history, deletion and answer feedback.
**Deliverables**
- End-to-end consolidated topic prediction and grounded Q&A.
**Exit gate**
- No answer can cite evidence not present in its evaluation; AI provider failure and insufficient evidence degrade safely.

### Phase 5 — Premium value and subscription commerce (1–2 iterations)
**Work**
- Report template and one initial premium report.
- Preview, purchase, async generation and secure download.
- Free/Plus/Premium entitlements, AI/report credits and usage ledger.
- Checkout, billing portal, webhook verification, retries and idempotency.
- Subscription lifecycle, cancellation, grace period and data retention rules.
- Pricing/plan experiments with configurable prices and quotas.
**Deliverables**
- Testable paid consumer journey.
**Exit gate**
- Checkout, entitlement grant/revoke, renewal, cancellation and report purchase pass end-to-end tests.

### Phase 6 — Retention and consumer growth (2 iterations)
**Work**
- Transit calculations and the daily outlook (My Day), then weekly/monthly horizons and life timeline.
- Personalised home refinements and saved insight resurfacing.
- Compatibility with explicit consent for both profiles.
- Hindi/Telugu critical journeys with human review.
- Opt-in notification preferences and frequency caps.
- SEO landing pages and shareable report links with expiry/revocation.
- Cohort analytics, referral experiments and onboarding optimisation.
**Deliverables**
- Retention features and regional growth foundation.
**Exit gate**
- Retention, localisation, consent and share-link controls pass product and QA review.

### Phase 7 — Mobile apps and advanced engagement (2–4 iterations; after web validation)
**Work**
- Expo app using shared API and design tokens.
- Push notifications, deep links and account/session management.
- Voice-based Ask Astro where language quality is validated.
- Family profiles with explicit access controls.
- Best Time Finder/Muhurta only after applicable calculation/rule validation.
- App-store privacy declarations and release process.
**Deliverables**
- iOS and Android consumer apps.
**Exit gate**
- Mobile feature parity for core journeys, accessibility and privacy review complete.

### Phase 8 — Beta hardening and launch (1–2 iterations)
**Work**
- Closed beta with diverse users across devices, ages and languages.
- Usability, accessibility, performance, security and privacy testing.
- Billing reconciliation, AI cost monitoring and incident runbooks.
- Backup/restore and data export/deletion drills.
- App support, feedback and moderation/abuse processes.
- Production readiness review and staged rollout.
**Exit gate**
- No unresolved critical security/privacy/calculation issues; support and rollback are ready.

## 4. Critical path and sequencing

**Birth profile → calculation facts → approved rules/evaluators → structured prediction → AI explanation → Astrology Details → saved history → subscription/report.**

Do not make Ask Astro the first engineering milestone. Without reliable structured evidence, conversational output will be difficult to trust, test or control economically.

## 5. Engineering workstreams

| Workstream | Responsibilities |
|---|---|
| Consumer web | Onboarding, home, predictions, chat, reports, profile |
| API/platform | Auth, ownership, profiles, jobs, API contracts, rate limits |
| Calculation | Time/location, ephemeris, chart facts, deterministic tests |
| Knowledge/evaluation | Source governance, rule schemas, release pipeline, evaluators |
| AI | Question classification, evidence retrieval, generation, citations, cost |
| Commerce | Plans, entitlements, usage ledger, payments, reports |
| Data/privacy | Consent, encryption, export/deletion, audit, retention |
| QA/reliability | Golden cases, E2E, accessibility, load, observability |
| Growth/localisation | Analytics, SEO, translations, lifecycle and notification experiments |

## 6. MVP release definition

MVP is ready for a controlled public beta when:
- Signup, onboarding and birth profile are complete.
- Core chart calculations pass golden tests.
- Parāśari, KP and Praśna rule packs are approved for the launch topic, and consolidation passes all policy cases.
- Ask Astro answers supported questions using structured evidence and abstains when needed.
- Astrology Details accurately reflects the underlying evaluation.
- Saved history and account deletion/export work.
- Free and paid entitlements are enforced server-side.
- At least one report or premium value path is purchasable in test/prod configuration.
- Privacy, security, accessibility, billing and operational checks pass.

## 7. Release gates and quality metrics

| Area | Gate |
|---|---|
| Calculation | 100% reproducibility for identical versioned inputs; reviewed golden vectors |
| Evidence | 100% of enabled prediction results contain rule/evidence provenance |
| AI | 100% of displayed citations validate; unsupported questions abstain |
| Privacy | No cross-account access in negative authorization tests |
| Billing | Webhook signature and idempotency tests pass |
| UX | Core onboarding and prediction flows pass usability testing |
| Accessibility | WCAG 2.2 AA review for web core journeys |
| Reliability | Monitoring, alerting, backup and restore tested |
| Economics | AI cost per active/paid user visible before scaling acquisition |

## 8. Product analytics events

Track a privacy-minimised event set:
- signup_started, signup_completed
- onboarding_started, onboarding_completed
- birth_profile_created, birth_time_precision_selected
- first_prediction_generated, prediction_opened, astrology_details_opened
- ask_astro_started, ask_astro_answered, ask_astro_abstained, answer_feedback_submitted
- report_previewed, report_purchased, report_generated
- paywall_viewed, checkout_started, subscription_activated, subscription_cancelled
- notification_opt_in, notification_opened
- profile_export_requested, account_deletion_requested

Do not place raw birth details or question text in analytics events.

## 9. Risks and mitigations

- **Three systems delay launch:** build one at a time, clear sources early, and use closed beta while the rest are finished.
- **Feature sprawl:** use the feature catalogue and phase exit gates.
- **Incorrect calculations:** independent golden tests and immutable settings.
- **Incomplete/rights-unclear knowledge:** approved rule lifecycle and rights gate.
- **AI hallucination:** evidence-only generation, citation validation and abstention.
- **High inference cost:** credits, routing, budgets and per-feature cost telemetry.
- **Privacy breach:** data minimisation, scoped authorization and negative tests.
- **Weak retention:** cohort experiments; do not use fear or notification spam.
- **Payment complexity:** provider abstraction and idempotent webhook processing.

## 10. Immediate execution checklist

1. Audit current app and calculate what is genuinely implemented.
2. Confirm repository build/test status and preserve current working functionality.
3. Produce a gap-to-requirement matrix against BRD/PRD.
4. Confirm the launch topic, name a reviewer per system and start clearing the three rule sources.
5. Implement the first complete vertical slice from onboarding to prediction to Astrology Details.
6. Only then expand topic coverage and AI question categories.
