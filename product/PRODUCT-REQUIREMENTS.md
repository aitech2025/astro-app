# Astro Product Requirements Document

Status: Proposed baseline v1.0

## Product vision
Astro is a multilingual Vedic Astrology SaaS platform for consumers and professional astrologers. It combines deterministic astronomical calculations, independent Parāśari, KP and Praśna interpretation engines, a source-traceable knowledge base, professional client workflows and AI-assisted explanations.

Astrology is a traditional belief and interpretive practice; predictive claims are not scientifically established. The product must not provide medical diagnosis, legal advice, investment advice or guaranteed outcomes.

## Audiences
### Consumer
Create self/family profiles; generate and explore charts; view daśā and transits; request system-specific interpretations; ask chart-grounded questions; save and export reports; choose language and Sanskrit terminology display.

### Professional astrologer
Create a practice workspace; manage clients, consent and birth profiles; generate and compare charts; record consultations and private notes; draft/review/deliver branded reports; invite team members; manage subscriptions and usage.

### Workspace administrator
Manage members, roles, billing, templates, retention, exports and audit history.

### Knowledge editor/reviewer
Verify sources, rules, translations and exceptions; run tests; publish immutable knowledge releases.

## Product principles
1. Keep Parāśari, KP and Praśna independent.
2. Separate calculation facts, rule evaluation and AI narrative.
3. Record exact calculation settings and knowledge release for every result.
4. Only approved rules power default interpretations.
5. Tenant isolation and client consent are foundational.
6. Localize UI and knowledge independently using canonical concept IDs.
7. Preserve uncertainty, birth-time precision and source provenance.

## Functional requirements
### Identity and tenancy
- Personal and professional workspaces; users may belong to multiple workspaces.
- Workspace-scoped RBAC: owner, admin, astrologer, assistant, reviewer.
- MFA support for professional workspaces; session/device management.
- Consent and notice-version history.
- Tenant authorization on every read/write; never trust tenant IDs from request bodies.

### Birth profiles and charts
- Capture date, local time, precision/uncertainty, place, coordinates and IANA timezone.
- Preserve raw input and normalized UTC instant separately.
- Unknown time must remain unknown; never silently substitute noon.
- Immutable versioned calculation settings: ephemeris, ayanāṃśa, zodiac, house convention, node mode, engine version and DST resolution.
- Recalculation creates a new immutable calculation run.

### Calculation
- Planetary positions, Lagna, rāśi, bhāvas/cusps, nakṣatra and pāda.
- Supported divisional charts, daśā and transit calculations.
- KP 249 subdivisions generated algorithmically with exact boundaries and documented method.
- Praśna chart generated from confirmed query timestamp and location.
- Deterministic, independently testable functions with provenance and warnings.

### Interpretation
- Each request selects exactly one primary system.
- Approved active rules only, by default.
- Return applied, skipped, conflicting and exceptional rules with reasons.
- Every conclusion exposes rule IDs, source references, evaluator version and knowledge release.
- Cross-system comparison returns separate result objects; never merges rule sets.
- Professional annotations do not alter canonical rules.

### AI
- AI explains calculation/evaluator output; it does not calculate planetary positions.
- Permission-aware retrieval from approved knowledge.
- Structured answers with validated citations, uncertainty and missing evidence.
- No identifiable client data sent to model providers unless explicitly enabled under suitable consent and data-processing terms.
- Abstain when sources or evidence are inadequate.

### Professional workflow
- Client records, consent, birth profiles, consultations, private notes and tasks.
- Report templates, preview, PDF export and localized sections.
- Expiring/revocable share links.
- Audit sensitive reads, exports, shares and edits.

### Localization
- Initial locale framework: English, Hindi, Telugu; Sanskrit terminology layer.
- BCP 47 locale identifiers; UI translations separate from rule/source content.
- Canonical concept IDs with IAST, Devanagari and locale-specific display forms.
- Human review for astrology-specific translation; machine translation is draft only.
- Fallback to configured locale then English.

### SaaS
- Subscription belongs to a workspace.
- Plans define seats, features, quotas and metered usage.
- Server-side entitlement enforcement.
- Idempotent usage ledger and verified billing webhooks.
- Past-due grace and cancellation preserve data and export access.

## Non-goals for initial release
Astrologer marketplace, live video, social network, automated health/legal/financial advice, guaranteed predictions, universal mixed-system judgment, or execution of arbitrary code embedded in knowledge records.

## Quality attributes
- Web accessibility target WCAG 2.2 AA; accessible mobile controls.
- p95 read API target under 500 ms excluding external services.
- Common chart calculation target under 2 seconds after warm-up, subject to benchmark.
- Encryption in transit/at rest, secret management, audit and PII-redacted logs.
- Automated cross-tenant negative tests; zero tolerated isolation failures.
- Export and deletion workflows; tested backups and restore.
- Observability for API latency, calculation failures, queue lag, AI cost and usage.

## MVP boundary
Authentication, personal/professional workspace, birth profiles, core chart, selected divisional chart and daśā, verified Parāśari/KP/Praśna rule packs, basic client management, sourced interpretation, report generation, English UI with localization infrastructure and Hindi/Telugu pilot flows. Live billing can begin in test mode.

## Success metrics
First-profile-to-first-chart activation; chart reproducibility; percentage of interpretations with complete provenance; professional first-client-to-first-report activation; weekly active professionals; report delivery; paid conversion/MRR; AI cost per report; tenant isolation test failures; privacy incidents.
