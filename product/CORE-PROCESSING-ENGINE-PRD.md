# Astro Core Processing and Prediction Engine — Product Requirements

**Status:** Draft for product and engineering review  
**Version:** 0.1  
**Scope:** Internal engine powering Astro's consumer B2C experience

## 1. Executive summary

Astro's core engine transforms a consumer's birth profile, or a confirmed question-time context, into reproducible calculations, evidence-backed interpretations and understandable predictions.

It is not an LLM that reads a chart and improvises. It is a governed processing system with five responsibilities:

1. Validate and normalize inputs.
2. Calculate astronomical and derived chart facts using explicit, versioned settings.
3. Evaluate approved, source-traceable rules within a specific astrological system.
4. Compose structured predictions retaining supporting, conflicting and limiting evidence.
5. Optionally explain those predictions through AI in the user's language.

**Product principle: Calculate first. Interpret second. Explain last.**

Consumers should not need to select Parāśari, KP or Praśna. The default experience is simple and consumer-oriented; optional Astrology Details makes the method and evidence inspectable.

## 2. Product vision and outcomes

### Vision
Provide a dependable, explainable and extensible processing foundation for personalised astrology experiences across Astro web and future mobile clients.

### Outcomes
- Reproducible calculations for identical inputs and settings.
- Predictions traceable to calculation snapshots, evaluator versions and immutable knowledge releases.
- Independent interpretation systems that cannot silently contaminate one another.
- Clear treatment of unknown/uncertain birth time, conflicting indicators and unsupported questions.
- English, Hindi and Telugu support as localisation quality permits.
- A controlled path to add topics, rules and methods without rewriting the engine.

### Non-goals
- Scientific validation or claims of guaranteed predictive accuracy.
- A general-purpose LLM astrologer that invents calculations or rules.
- Arbitrary executable code embedded in knowledge files.
- Consultations, astrologer marketplace, professional CRM or team workspaces.
- Medical diagnosis, treatment recommendations, legal or investment advice.
- Automatic commercial use of copyrighted source material without rights review.
- Enabling every astrological method and topic in the first release.

## 3. Users and stakeholders

| Actor | Need |
|---|---|
| Consumer | Understandable personalised prediction without technical knowledge |
| Curious consumer | Optional method, chart-factor and source explanation |
| Product administrator | Control capabilities and stable knowledge releases |
| Knowledge editor/reviewer | Convert source passages into governed, testable rules |
| Domain reviewer | Validate tradition-specific meaning, exceptions and conflicts |
| Engineer/operator | Diagnose calculation, evaluation, latency and generation failures |
| Privacy/support operator | Trace a result while protecting personal birth data |

Consumers do not author or approve rules. Knowledge operations must be permissioned and audited.

## 4. Product principles and invariants

1. **Deterministic calculation:** astronomy and derived facts come from versioned code and explicit settings.
2. **System isolation:** Parāśari, KP and Praśna have separate evaluators, rule namespaces and versions.
3. **Evidence before prose:** no production conclusion without traceable evaluator evidence.
4. **Approved knowledge only:** draft, unverified or rejected rules cannot enter production evaluation.
5. **No hidden defaults:** zodiac, ayanāṃśa, house convention, node mode, ephemeris and time handling are explicit and persisted.
6. **Unknown remains unknown:** never fabricate noon, Lagna, houses or time-dependent results when birth time is unavailable.
7. **Immutable history:** recalculation creates a new calculation; it does not overwrite a historical result.
8. **AI is subordinate:** AI explains supplied evidence; it cannot calculate, change rules or add unsupported claims.
9. **Abstention is valid:** insufficient, contradictory or unsupported evidence results in a limitation or abstention, not a confident guess.
10. **Consumer-first presentation:** technical terms are progressively disclosed, not forced into the default interface.
11. **Privacy by design:** minimise birth and question data sent to external model providers.
12. **No probability theatre:** an arbitrary rule score must not be presented as statistically calibrated probability.

## 5. Scope and release boundaries

### Core engine MVP
- Validated birth-profile input and time/location normalization.
- Ephemeris adapter and core planetary positions.
- Lagna, rāśi, bhāva/cusp, nakṣatra and pāda calculations under approved settings.
- Vimśottarī daśā foundation.
- Immutable calculation snapshots and normalized chart facts.
- Knowledge source, concept and rule schemas.
- Rule validation, review state and immutable knowledge release.
- One production evaluator and one bounded topic as the first vertical slice.
- Structured prediction with evidence, conflicts, limitations and time window.
- AI explanation with evidence/citation validation and abstention.
- Internal diagnostics and replay capability.

### Subsequent releases
- More divisional charts, transits and topics.
- KP calculations and independent KP evaluator.
- Praśna workflow and independent evaluator.
- Multiple corroborating methods under explicit product policy.
- Expanded reports, Ask Astro routing and language coverage.
- Advanced timing techniques only after independent validation.

### First vertical slice
Recommended: **Birth profile → core chart → one approved evaluator → career interpretation → evidence → consumer explanation.**

Career is a proposed bounded starting domain, not a claim that its source corpus is complete. Product and domain reviewers must approve the initial topic and system before implementation.

## 6. Input and context requirements

### Birth-chart request
- User-owned birth profile and input version.
- Birth date as locally recorded.
- Local birth time when known.
- Precision: exact, rounded, approximate or unknown.
- Uncertainty interval/notes where supplied.
- Birthplace coordinates and place label.
- IANA timezone and DST fold/resolution where ambiguous.
- Explicit calculation profile/settings or named versioned default.
- Requested topic, period and locale.

Retain raw user input separately from normalized values. Corrected birth details create a new calculation input snapshot.

### Praśna request
- User question and topic.
- User-confirmed question timestamp.
- Timezone and location, including coordinates.
- Explicit Praśna calculation profile.
- Consent and privacy context.

Do not substitute server time or account location for confirmed question time/location. Preserve question edits as revisions.

### Validation behavior
- Reject impossible dates, invalid coordinates and nonexistent local times.
- Require explicit DST fold selection for ambiguous local times.
- Preserve unknown birth time as null.
- Mark dependent outputs unavailable or limited when precision is inadequate.
- Distinguish input validation errors from domain warnings.

## 7. Functional requirements

| ID | Requirement | Expected behavior |
|---|---|---|
| FR-01 | Input normalization | Validate dates, local times, coordinates, IANA timezone, DST and precision; preserve raw and normalized inputs |
| FR-02 | Calculation profiles | Version explicit ephemeris, zodiac, ayanāṃśa, house/cusp convention, node mode and algorithms |
| FR-03 | Astronomy | Calculate supported planetary positions through a replaceable ephemeris adapter |
| FR-04 | Derived facts | Calculate supported Lagna, rāśi, houses/cusps, nakṣatra, pāda, divisional charts, daśā and transits |
| FR-05 | Immutable calculation | Persist input/settings, engine/provider versions, warnings and result hash; recalculation creates a new record |
| FR-06 | Source registry | Register bibliographic metadata, edition, language, translator, rights, checksum and passage references |
| FR-07 | Rule governance | Typed rules with stable IDs, conditions, required facts, interpretation, exceptions, conflicts, tests and approval history |
| FR-08 | Independent evaluators | Common contract with separate Parāśari, KP and Praśna implementations |
| FR-09 | Evidence/conflicts | Record applied, skipped and failed rules, reasons, supporting/conflicting evidence and limitations |
| FR-10 | Prediction composition | Create a stable prediction object with topic, time window, factors, limitations and provenance |
| FR-11 | AI explanation | Explain structured results in the selected locale; validate every referenced rule/source |
| FR-12 | Ask Astro routing | Distinguish natal-chart analysis from Praśna; ask for missing context or abstain |
| FR-13 | Historical replay | Authorized replay uses original inputs, engine and knowledge versions without overwriting original |
| FR-14 | Consumer transparency | Prediction first; optional Astrology Details exposes method, factors, settings and references |
| FR-15 | Audit/observability | Record versions, durations, failures and cost without raw birth data in general logs |

## 8. Prediction result contract

A prediction is a versioned product object, not just generated prose.

| Field | Purpose |
|---|---|
| prediction_id | Stable result identifier |
| subject_profile_id | Owner-scoped profile reference |
| topic | Canonical topic ID |
| period | Start/end and timezone semantics |
| summary | Consumer-facing conclusion |
| supporting_factors | Evidence-backed supportive indicators |
| cautionary_factors | Contradictory or limiting indicators |
| timing_indicators | Relevant period/transit references |
| uncertainty | Data and interpretive limitations |
| abstention | Whether and why no conclusion was produced |
| calculation_id | Immutable calculation snapshot |
| evaluator_system/version | Exact evaluator identity |
| knowledge_release_id | Immutable rule release |
| evidence_refs | Rule, fact and source references |
| explanation_id/version | Optional generated explanation metadata |

Keep structured evaluation independent from generated text. Regenerating a translation must not silently re-evaluate the chart.

## 9. Consumer experience requirements

- Begin with an understandable summary.
- Use balanced, non-deterministic language; avoid fear and fatalism.
- Present a clear time window.
- Distinguish general outlook from a specific period.
- Show opportunities and areas to approach thoughtfully, not guaranteed events.
- Show uncertainty for approximate or unknown birth time.
- Offer Astrology Details as optional progressive disclosure.
- Preserve canonical concepts across English, Hindi and Telugu.
- Treat user feedback as usability evidence, not proof of astrological correctness.

## 10. Non-functional requirements

| Area | Requirement / initial target |
|---|---|
| Reproducibility | Same inputs, settings and engine version yield identical canonical output |
| Read API | p95 under 500 ms, excluding external services |
| Common calculation | Target under 2 seconds after warm-up; benchmark before commitment |
| Reliability | Failures observable and retries idempotent |
| Scalability | Stateless API and independently scalable workers |
| Security | Ownership checks, encryption, secrets management and audit |
| Privacy | PII-redacted logs; minimum necessary model-provider data |
| Accessibility | WCAG 2.2 AA target |
| Localization | Locale-aware formatting and reviewed terminology |
| Versioning | Calculation, evaluator, release, prompt and model versions recorded |
| Recovery | Backups, restore tests and retained historical dependencies |

## 11. Safety and responsible presentation

Astrology is a traditional belief and interpretive practice; predictive claims are not scientifically established. Astro must not imply certainty or guaranteed outcomes. It must not provide diagnosis/treatment, legal advice or investment recommendations. Wellbeing and money topics remain general interpretive content; high-stakes requests should be redirected or declined.

Avoid fear-based urgency, claims that a paid report prevents harm, or deterministic judgments about marriage, health, death, pregnancy or financial success.

## 12. Success metrics

**Engineering:** calculation reproducibility; golden-test pass rate; source/provenance completeness; evidence completeness; unsupported-claim and citation-validation failure rates; calculation/evaluation failures; p95 latency.

**Product:** time from birth-profile completion to first useful prediction; prediction engagement; Ask Astro answer/abstention rates; Astrology Details open rate; clarity/usefulness feedback; cost per prediction and active user.

Engagement and satisfaction are not substitutes for calculation correctness or evidence quality.

## 13. First production-slice acceptance criteria

1. Timezone/DST normalization passes boundary tests.
2. Calculation outputs match approved golden vectors within documented tolerances.
3. Settings and versions are persisted and replayable.
4. Enabled rules have verified source references, reviewer approval and positive/negative tests.
5. Draft/unapproved rules cannot load in production.
6. Every conclusion points to structured evidence or the result abstains.
7. Conflicting and missing evidence is represented explicitly.
8. AI cannot add unreferenced rule IDs or unsupported chart facts.
9. Historical results remain unchanged after new releases.
10. Ownership, privacy, audit and failure paths pass tests.
11. Consumer language is balanced and does not imply scientific certainty.

## 14. Dependencies and risks

- Commercial ephemeris licensing and deployment obligations.
- Accuracy and encoding quality of extracted source material.
- Rights to source texts, translations and derived commercial content.
- Qualified domain reviewers for rule validation.
- Birth-time uncertainty and conflicting traditional conventions.
- LLM privacy terms, latency, availability and cost.
- Localization quality for technical concepts.
- Product policy for default evaluator selection and cross-system corroboration.

## 15. Open decisions for review

| ID | Decision | Proposed starting point |
|---|---|---|
| PD-01 | First production evaluator | Select one after domain/source audit; do not enable all simultaneously |
| PD-02 | First prediction topic | Career as bounded slice, subject to approval |
| PD-03 | Default calculation profile | Approve one explicit profile; expose it in Astrology Details |
| PD-04 | Ephemeris provider | Licensing and accuracy assessment before selection |
| PD-05 | House/cusp conventions | Document supported conventions and compatibility |
| PD-06 | Rule review authority | Named domain reviewer plus engineering validation |
| PD-07 | Prediction period semantics | Define timezone, boundaries and refresh policy |
| PD-08 | Confidence display | No probability score; evidence coverage only if validated |
| PD-09 | Cross-system corroboration | Disabled until policy and presentation are reviewed |
| PD-10 | Source text licensing | Verify commercial rights before production use |

## 16. Related documents

- [Existing product requirements](PRODUCT-REQUIREMENTS.md)
- [Existing feature catalogue](FEATURE-CATALOG.md)
- [Knowledge and calculation governance](KNOWLEDGE-AND-CALCULATION-GOVERNANCE.md)
- [Core engine feature catalogue](CORE-PROCESSING-ENGINE-FEATURES.md)
- [Core engine architecture](../architecture/CORE-PROCESSING-ENGINE-ARCHITECTURE.md)
- [Implementation roadmap](../delivery/IMPLEMENTATION-ROADMAP.md)
