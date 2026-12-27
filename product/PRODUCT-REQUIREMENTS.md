# Astro Product Requirements Document

Status: Consumer-first B2C baseline v2.0

## Product vision
Astro is a multilingual, consumer-first astrology and personal-guidance platform. It delivers understandable, personalised predictions through a simple everyday experience, powered internally by distinct Parāśari, KP and Praśna calculation and interpretation capabilities.

**Consumer promise:** Your life. Your questions. Your cosmic guidance.

Consumers should not need to know or choose an astrology practice to use Astro. Technical details remain available through an optional **Astrology Details** view. The product combines the separate conclusions of the three systems into one consolidated prediction, following the [consolidated prediction policy](CONSOLIDATED-PREDICTION-POLICY.md). It must never conceal what each system concluded, or mix their rules.

Astrology is a traditional belief and interpretive practice; predictive claims are not scientifically established. Astro must not provide medical diagnosis, legal advice, investment advice or guaranteed outcomes.

## Target audience and business model
- Primary: mass-market consumers seeking accessible daily and personalised astrology.
- Monetisation: freemium B2C with premium subscription and one-time reports.
- Experience: hybrid — conversational AI guidance plus structured predictions and reports.
- Channels: responsive web first, followed by iOS and Android experiences sharing the same API.
- Languages: English, Hindi and Telugu initially; Sanskrit terminology support and architecture for additional locales.
- Explicit launch exclusion: no astrologer consultation marketplace, live consultations or professional practice-management product in the initial strategy.

## Product principles
1. Lead with the consumer's question or life topic, not astrology terminology.
2. Keep Parāśari, KP and Praśna engines and rules independent internally.
3. A consumer does not have to select a system; Astro runs every system the question supports and gives one consolidated answer.
4. Separate astronomical calculation facts, rule evaluation and AI narrative.
5. Every prediction is traceable to calculation settings, evaluator, knowledge release and evidence.
6. AI explains structured results; it never invents astronomical facts or unapproved rules.
7. Make uncertainty, missing birth-time precision and conflicting evidence clear.
8. Technical transparency is optional but accessible through Astrology Details.
9. Localize UI and knowledge independently using canonical concept IDs.
10. Avoid fear-based, deterministic or manipulative engagement.

## Consumer journeys
### Onboarding
- Explain the service and provide a concise traditional-practice disclaimer.
- Select language.
- Sign up with low-friction authentication.
- Capture birth date, time, time precision/uncertainty, birthplace and timezone.
- Allow users to mark time as unknown or approximate; never silently substitute noon.
- Confirm normalized birth details before generating a chart.
- Deliver a useful first personalised insight quickly.
- Invite the user to explore Astrology Details without making it mandatory.

### Home
- Latest consolidated prediction; daily outlook when released.
- Today’s overview across selected life areas.
- Relevant upcoming periods and saved questions.
- Clear route to Ask Astro and deeper predictions.
- User-controlled notification preferences.

### Predictions
- Daily, weekly, monthly and annual outlooks.
- Career and work.
- Love, relationships and marriage.
- Money and financial themes (not investment advice).
- Family and home.
- Education and personal growth.
- Wellbeing themes (not diagnosis or treatment).
- Major life-period timeline.
- Each result includes a plain-language summary, relevant time window, balanced guidance and optional Astrology Details.

### Ask Astro
- Natural-language questions in supported languages.
- Conversational follow-up with relevant user context and consent.
- Confirm the question time and place, so that Praśna can be included alongside the birth-chart systems.
- Give one consolidated answer with its agreement label; keep birth-chart and question-time results distinct in Astrology Details.
- If the question is not suitable for a supported method or evidence is inadequate, explain the limitation and abstain.
- Responses are grounded in structured calculation and approved evaluator evidence.
- Provide concise answer first, then supporting context and optional technical detail.

### Compatibility
- User-controlled profiles for two people, with appropriate consent.
- Relationship overview, strengths, areas needing understanding and optional traditional matching details.
- Avoid deterministic labels or claims about relationship success.
- No collection of another person's sensitive data without appropriate permission.

### Reports
- Personal life overview.
- Career and education report.
- Relationship and compatibility report.
- Annual outlook.
- Downloadable and shareable reports with privacy controls and revocable links.

### Astrology Details
- Optional detail panel on a prediction or report.
- Show selected method(s), relevant chart factors, periods, houses, planets, cusps/significators where applicable, rule references and source citations.
- Show calculation settings, birth-time precision, evaluator version and knowledge release.
- Explain technical terms in accessible language.
- Never imply that technical detail is scientifically validated evidence.

### Profile and settings
- Birth profiles and family profiles.
- Saved predictions, conversations and reports.
- Language, notification and privacy preferences.
- Subscription, usage and payment history.
- Data export, deletion and consent controls.

## Internal astrology capabilities
- Parāśari: chart factors, divisional charts, daśā, yogas, transits and approved topic-specific evaluators.
- KP: cusps, sub-lords, significators, ruling planets, event-oriented evaluation and supported horary workflows.
- Praśna: question, exact timestamp/timezone and location capture, chart generation and tradition-specific evaluation.
- Engines remain separately versioned and testable. Consolidation combines their conclusions, never their rules, and never produces an untraceable score.
- Question-led results consolidate all three systems. Results without a question, such as daily outlooks, consolidate Parāśari and KP.

## Calculation requirements
- Capture date, local time, precision/uncertainty, place, coordinates and IANA timezone.
- Preserve raw input and normalized UTC instant separately.
- Unknown time remains unknown.
- Immutable calculation settings: ephemeris, ayanāṃśa, zodiac, house convention, node mode, engine version and DST resolution.
- Planetary positions, Lagna, rāśi, bhāvas/cusps, nakṣatra and pāda.
- Supported divisional charts, daśā and transit calculations.
- KP 249 subdivisions generated algorithmically with exact boundaries and documented method.
- Praśna chart generated from confirmed query timestamp and location.
- Deterministic functions with provenance, warnings and golden test vectors.

## Interpretation and AI
- Approved active rules only by default.
- Each evaluation records applied, skipped, conflicting and exceptional rules with reasons.
- Every conclusion exposes internal evidence IDs, rule IDs, source references, evaluator version and knowledge release.
- AI receives structured facts and evaluator evidence, not authority to calculate positions or invent rules.
- Validate citations against retrieved IDs; abstain when evidence is inadequate.
- Record model, prompt version, usage and cost.
- Do not send identifiable personal/birth data to model providers by default; apply consent, minimisation and provider terms.

## Identity, privacy and security
- Personal consumer account and user-owned profiles.
- Family profiles with explicit access controls and consent safeguards.
- Adults only at launch: decline accounts and birth profiles for people under 18. India's limits on tracking and targeting children start on 13 May 2027; get legal advice before allowing under-18 profiles.
- MFA/session management where appropriate.
- Tenant/user authorization on every read/write.
- Encryption in transit and at rest; PII-redacted logs.
- Audit sensitive reads, exports, shares and account changes.
- Expiring/revocable share links; data export and deletion workflows.
- No professional multi-seat workspace requirement for MVP.

## Localization
- Initial UI locales: English, Hindi and Telugu; Sanskrit terminology layer.
- BCP 47 locale identifiers; UI translations separate from rule/source content.
- Canonical concept IDs with IAST, Devanagari and locale-specific display forms.
- Human review for astrology-specific translation; machine translation is draft only.
- Fallback to configured locale then English.
- AI response language must follow the user's selected locale while preserving canonical technical terms in Astrology Details.

## SaaS and monetisation
- Subscription belongs to a personal consumer account.
- Freemium with paid monthly/annual plans and one-time report purchases.
- Entitlements include profiles, saved history, report credits, AI question credits and premium prediction categories.
- Meter expensive operations; core calculation integrity must not be compromised by quotas.
- Server-side entitlement enforcement, append-only usage ledger and verified billing webhooks.
- Preserve user data and export access on cancellation.

## Non-goals for initial release
Astrologer marketplace, live consultations, professional CRM, team workspaces, social network, live video, automated health/legal/financial advice, guaranteed predictions, mixing rules between systems, or arbitrary code execution from knowledge records.

## Quality attributes
- Web accessibility target WCAG 2.2 AA; accessible mobile controls.
- p95 read API target under 500 ms excluding external services.
- Common chart calculation target under 2 seconds after warm-up, subject to benchmark.
- Encryption in transit/at rest, secret management, audit and PII-redacted logs.
- Automated authorization and privacy negative tests.
- Export/deletion workflows; tested backups and restore.
- Observability for API latency, calculation failures, queue lag, AI cost and usage.
- Personalised predictions are reproducible from stored inputs, calculation settings and versioned knowledge.

## MVP boundary
Responsive consumer web app; low-friction onboarding; birth profile; reliable core chart; independent Parāśari, KP and Praśna evaluators for one launch topic (proposed: career); one consolidated prediction per question; Ask Astro for supported questions on that topic; optional Astrology Details showing each system; saved history; one high-quality report; English launch with Hindi/Telugu-ready architecture and pilot translations; freemium entitlements and test-mode billing.

**Next after launch:** daily outlook, once transit calculations are tested; then more topics, weekly/monthly outlooks and compatibility.

## Success metrics
- Onboarding completion and birth-profile completion.
- Time from signup to first useful personalised prediction.
- First-week activation and D1/D7/D30 retention.
- Daily/weekly prediction engagement.
- Ask Astro questions per active user and useful-answer feedback.
- Astrology Details open rate and technical trust feedback.
- Free-to-paid conversion, paid retention, MRR and report purchase rate.
- AI cost per active user and per paid subscriber.
- Prediction evidence/provenance completeness.
- Chart reproducibility, calculation failure rate and privacy incidents.
