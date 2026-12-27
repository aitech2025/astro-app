# Astro Business Requirements Document (BRD)

Status: Approved product direction — consumer-first B2C
Version: 1.0
Audience: Product, design, engineering, QA, growth and operations

## 1. Business vision

Astro is a mass-premium consumer astrology platform that helps people explore personalised traditional astrological guidance through simple predictions, conversational questions and structured reports.

**Promise:** Your life. Your questions. Your cosmic guidance.

Astro competes for consumer attention and subscription spend currently served by products such as AstroSage and AstroTalk. It differentiates through an approachable prediction-first experience, personalised context, a hybrid conversational/report format and optional transparency into the astrological reasoning.

## 2. Approved strategic decisions

| Decision | Approved direction |
|---|---|
| Primary audience | Mass-premium consumers |
| Initial geography | India; international expansion after validation |
| Business model | B2C freemium with premium subscriptions and optional one-time reports |
| Prediction experience | Hybrid: conversational AI plus structured predictions/reports |
| Consultations | Excluded; no astrologer marketplace or live consultations |
| Astrology systems | Parāśari, KP and Praśna are evaluated independently, then consolidated into one prediction (decided 2026-12-27) |
| Consumer presentation | Prediction-first; consumers do not need to choose or learn a system |
| Technical transparency | Optional "Astrology Details" tab/panel on supported results |
| Initial languages | English, Hindi and Telugu |
| Initial client priority | Responsive web; mobile apps follow shared APIs |

## 3. Business objectives

1. Acquire consumers through useful free personalised experiences.
2. Establish repeat engagement through daily guidance, topic predictions and Ask Astro.
3. Convert engaged users through differentiated premium predictions, reports and higher AI allowances.
4. Build trust through reproducible calculations, careful language, transparent limitations and optional Astrology Details.
5. Create a scalable consumer product without consultation operations or professional-workspace complexity.

## 4. Target users and needs

### Primary: curious everyday consumer
Wants accessible daily guidance, simple explanations and a low-friction start. May not know astrology terminology.

### Secondary: engaged astrology consumer
Wants personalised predictions about career, relationships, marriage, family, education and life periods; values saved history and deeper reports.

### Premium-intent consumer
Wants more questions, longer prediction horizons, detailed reports, compatibility and richer personalisation.

### Technically curious consumer
Wants to inspect chart placements, methods and supporting factors, but should not be forced into a technical workflow.

## 5. Customer value proposition

- Personalised rather than only generic zodiac-sign content.
- Clear answer first; deeper explanation when requested.
- Conversational questions and structured reports in one experience.
- One profile powering supported personal predictions.
- Optional view into the method and evidence.
- Multilingual and mobile-friendly experience.
- No pressure to book a consultation or purchase remedies.

## 6. Scope

### In scope for initial release
- Consumer identity, onboarding and birth profile.
- Consolidated Parāśari, KP and Praśna prediction on one launch topic.
- Ask Astro with grounded answers.
- Optional Astrology Details.
- Saved predictions and conversation history.
- One paid report.
- Freemium plans, subscription checkout and usage limits.
- English-first launch with Hindi/Telugu-ready architecture and reviewed pilot translations.
- Privacy, consent, export and deletion.

### Later scope
- Daily outlook (first after launch), then weekly/monthly/annual horizons and life timeline.
- Compatibility and additional reports.
- Hindi/Telugu full journeys.
- Mobile apps and push notifications.
- Family profiles, voice and personalised timing tools.

### Explicitly excluded
- Astrologer marketplace, consultations, live chat/video or booking.
- Professional CRM, practitioner workspaces and team collaboration.
- Social network and public prediction feeds.
- Remedy, gemstone or product commerce.
- Medical diagnosis, legal advice, investment advice or guaranteed outcomes.

## 7. Business requirements

| ID | Requirement | Priority | Acceptance measure |
|---|---|---|---|
| BR-01 | User can create an account and complete onboarding | P0 | Signup-to-profile flow works on supported devices |
| BR-02 | User can create a birth profile with exact, approximate or unknown time | P0 | Precision is preserved; no invented default time |
| BR-03 | User receives a useful first personalised prediction | P0 | First value delivered in onboarding journey |
| BR-04 | User receives one consolidated prediction from three systems on the launch topic | P0 | Each system's conclusion, the agreement label, time window and evidence are recorded |
| BR-16 | User can view a daily outlook and further topics | P1 | Transit calculations and topic rule packs approved |
| BR-05 | User can ask natural-language questions | P0 | Answer grounded in structured evaluator evidence or safely abstains |
| BR-06 | User can inspect optional Astrology Details | P0 | Method, evidence and limitations are traceable |
| BR-07 | User can save and revisit results | P0 | Account-scoped history and deletion controls |
| BR-08 | User can purchase a premium subscription/report | P0 | Test-mode checkout, entitlements and webhook lifecycle pass |
| BR-09 | User can view clear plan limits and usage | P0 | Backend enforces entitlements; UI shows remaining allowance |
| BR-10 | User can manage privacy, consent and data rights | P0 | Export/deletion workflows tested |
| BR-11 | User can view longer prediction horizons and timeline | P1 | Versioned periods and uncertainty displayed |
| BR-12 | User can explore compatibility | P1 | Consent-aware two-profile flow |
| BR-13 | User can use Hindi and Telugu critical journeys | P1 | Human-reviewed translations for launched flows |
| BR-14 | User can use mobile apps and opt-in notifications | P1/P2 | Shared API and notification controls |
| BR-15 | User can use voice and personalised timing tools | P2 | Language and safety validation complete |

## 8. Business model

- Free tier provides a meaningful product experience and controlled Ask Astro allowance.
- Paid plans add expanded personal predictions, longer horizons, reports, compatibility and higher AI/report allowances.
- One-time reports are optional purchases.
- Pricing hypotheses are maintained in `SAAS-PLANS-AND-ENTITLEMENTS.md`; do not hard-code them.
- No revenue assumptions depend on consultations or commissions.

## 9. Success measures

North-star candidate: **weekly active consumers receiving at least one personalised, evidence-backed insight**.

Track:
- Acquisition: landing-to-signup conversion, source and CAC.
- Activation: onboarding completion, birth-profile completion, time to first prediction.
- Engagement: D1/D7/D30 retention, weekly active users, daily prediction opens, Ask Astro sessions.
- Value: answer helpfulness, report completion, Astrology Details engagement.
- Monetisation: free-to-paid conversion, MRR, ARPPU, report attach rate, renewal and churn.
- Economics: AI cost per active and paid user, gross margin by plan.
- Trust: calculation reproducibility, provenance completeness, abstention quality, privacy incidents and complaint rate.

Targets must be baselined in beta and then set from observed cohorts; avoid treating unvalidated targets as market benchmarks.

## 10. Non-functional and governance requirements

- Adults only at launch: no accounts or birth profiles for people under 18.
- Personal/birth data is sensitive personal information: minimise collection, secure it and provide meaningful consent and deletion.
- Every result is reproducible from input snapshot, calculation settings, engine version and knowledge release.
- Astrology is presented as traditional belief/interpretive practice, not scientifically established forecasting.
- No fear-based urgency, deterministic guarantees or manipulative notifications.
- AI explains approved structured evidence; it cannot invent astronomical facts or rules.
- Source rights and expert review are mandatory for published knowledge rules.
- WCAG 2.2 AA target for web; mobile accessibility and localisation quality.
- Billing webhooks are verified and idempotent; entitlements are enforced server-side.

## 11. Key business risks

| Risk | Mitigation |
|---|---|
| Strong incumbents and acquisition cost | Focus on personalisation, language, hybrid experience and organic share/search loops |
| Weak trust in predictions | Narrow validated scope, provenance, transparent limitations and feedback |
| AI cost exceeds subscription value | Credits, model routing, caching only non-personal assets and cost dashboards |
| Birth-time inaccuracies | Capture precision and uncertainty; abstain from unsupported analysis |
| Copyright/source rights | Metadata-first corpus, rights review and original summaries. Launch needs cleared sources for all three systems; KP and Praśna have none yet |
| Privacy concerns | Data minimisation, access controls, export/deletion and security testing |
| Feature sprawl | Gate roadmap by retention, quality and willingness-to-pay |

## 12. Approval baseline

This BRD supersedes any earlier professional-first or consultation-led commercial assumptions. The three astrology systems remain core internal capabilities, but the product is consumer-first. Changes to audience, monetisation or consultation exclusion require an explicit product decision.
