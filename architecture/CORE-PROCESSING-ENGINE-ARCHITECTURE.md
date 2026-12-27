# Astro Core Processing and Prediction Engine — Architecture

**Status:** Draft for architecture review  
**Version:** 0.1  
**Style:** Modular monolith with independently scalable workers  
**Baseline:** FastAPI/Python, PostgreSQL and Next.js consumer client

## 1. Architectural objective

Provide a deterministic, versioned processing pipeline that transforms validated user context into chart facts, tradition-specific evaluation evidence and consumer-facing predictions.

The enforced boundary is:

**Input normalization → Astronomy calculation → Chart facts → Rule evaluation per system → Consolidation → Prediction composition → AI explanation**

The LLM is not part of the deterministic calculation path and cannot execute or author production rules.

## 2. Architecture principles

1. Modular monolith first; split services only when operational evidence justifies it.
2. Pure deterministic calculation functions wherever practical.
3. Explicit calculation profiles and versioned algorithm dependencies.
4. Immutable calculation snapshots and knowledge releases.
5. Independent Parāśari, KP and Praśna evaluator modules.
6. Typed facts and typed rules; no arbitrary code execution from repository knowledge.
7. Evidence-first interpretation and explicit abstention.
8. AI provider abstraction and strict evidence-grounding validation.
9. Account-level isolation, audit and privacy by default.
10. Reproducibility across code, data, settings and model/prompt versions.

## 3. Logical architecture

    Consumer Web / Mobile
             |
             v
    FastAPI API + Auth + Ownership + Entitlements
             |
             v
    Request Orchestrator
             |
       +-----+---------------------+
       |                           |
       v                           v
    Input & Context             Question Router
       |
       v
    Calculation Orchestrator
       |
       v
    Astronomy Domain
      - Time / Place
      - Ephemeris Adapter
      - Planetary Positions
      - Houses / Cusps
      - Nakshatra / Pada
      - Divisional Charts
      - Dasha
      - Transits
       |
       v
    Immutable Calculation Snapshot
       |
       v
    Typed Chart Facts
       |
       v
    Interpretation Orchestrator
       |
       +---------------+---------------+
       |               |               |
       v               v               v
    Parashari          KP            Prashna
    Evaluator       Evaluator       Evaluator
       |               |               |
       +---------------+---------------+
                       |
                       v
         Separate System Conclusions
                       |
                       v
             Consolidation (versioned)
                       |
                       v
               Prediction Composer
                       |
                 +-----+------+
                 |            |
                 v            v
             Stored       AI Explanation
             Prediction       |
                              v
                     Citation / Safety Validator
                              |
                              v
                       Consumer Response

    Knowledge authoring pipeline:
    Source Registry → Concepts → Rule Candidates → Validation
    → Review/Approval → Immutable Knowledge Release
    → Evaluator Rule Repository

## 4. Deployment topology

### Initial deployment
- Next.js web client.
- FastAPI application as modular monolith.
- PostgreSQL for transactional state, calculation snapshots, facts, knowledge metadata and results.
- Object storage for permitted source artifacts, report files and large immutable artifacts.
- Worker process for long-running calculations, AI generation, report rendering and ingestion.
- Optional Redis/queue when asynchronous volume and retry requirements justify it.
- External ephemeris and LLM providers behind adapters.

Do not introduce a separate microservice for every evaluator or calculation module in the first implementation. Keep clear package boundaries and interfaces so extraction remains possible.

| Runtime | Responsibility |
|---|---|
| Web | Input, prediction display, Ask Astro, Astrology Details |
| API | Authentication, validation, orchestration and authorization |
| Worker | Async calculation/evaluation, AI generation, reports and ingestion |
| PostgreSQL | Durable source of truth and versioned records |
| Object storage | Licensed source artifacts, reports and large artifacts |
| Ephemeris adapter | Provider-specific astronomy calls |
| LLM adapter | Explanation generation only |

## 5. Domain module boundaries

### 5.1 Input and context
- Validate birth profile or Praśna request.
- Resolve local time using IANA timezone and DST fold.
- Validate coordinates and location provenance.
- Preserve raw input and normalized values.
- Resolve explicit calculation profile.
- Apply consent, ownership and entitlement checks.

Output: immutable normalized calculation request.

### 5.2 Astronomy domain

Suggested modules:
- time_location
- ephemeris
- planetary_positions
- zodiac
- houses
- nakshatra
- divisional_charts
- dasha
- transits
- kp_subdivisions

Responsibilities:
- Execute astronomical calculations.
- Derive chart geometry and supported chart facts.
- Expose pure functions with explicit inputs/settings.
- Return typed values, warnings and algorithm provenance.

The ephemeris provider must be replaceable. Evaluate accuracy, supported date range, deployment constraints and commercial license before choosing a provider. Swiss Ephemeris is a candidate for evaluation, not a pre-approved dependency.

### 5.3 Chart-facts domain

Normalize calculation output into typed facts:
- Planetary longitude, latitude, speed and motion state.
- Sign/rāśi and house placement.
- Ascendant/Lagna.
- Nakṣatra and pāda.
- House cusp and angular relationships.
- Daśā lord and period boundaries.
- Divisional chart placements.
- Transit positions and relationships.

Each fact carries:
- Stable fact type ID.
- Value and canonical unit/representation.
- Calculation ID.
- Derivation/algorithm ID.
- Applicable settings.
- Quality/availability status.
- Warnings and precision context.

Evaluator modules must not recalculate astronomical values independently.

### 5.4 Knowledge domain

Submodules:
- Source registry and artifacts.
- Page/verse references.
- Canonical concepts and terminology.
- Rule schema and validation.
- Rule review and approval.
- Release builder and manifest.
- Runtime rule repository.

Knowledge files are declarative data. Never import or execute Python/JavaScript from the knowledge repository. Rule conditions use a constrained operator vocabulary, typed fact paths and validated operands.

### 5.5 Interpretation domain

A common interface is permitted; rule semantics remain independent.

    class AstrologyEvaluator(Protocol):
        system_id: str
        evaluator_version: str

        def evaluate(
            self,
            facts: ChartFactSet,
            request: PredictionRequest,
            release: KnowledgeRelease,
        ) -> EvaluationResult:
            ...

Implement:
- ParashariEvaluator
- KPEvaluator
- PrashnaEvaluator

The orchestrator runs every evaluator the request supports: all three for a question with a confirmed time and place, and Parāśari and KP when there is no question. Each runs separately, with its own calculation profile, and cannot read another's output.

### 5.5a Consolidation

A pure function takes the evaluation results for one topic and period and returns the agreement label, consolidated outcome and shared time windows defined in the [consolidated prediction policy](../product/CONSOLIDATED-PREDICTION-POLICY.md). It records the policy version, keeps every system result, and never produces a numeric score. If one evaluator fails, the others continue and the failed system is listed as abstained.

### 5.6 Prediction composer

- Group evaluator evidence by topic and time window.
- Preserve supporting and conflicting factors.
- Apply reviewed presentation policies.
- Identify unsupported/insufficient cases.
- Produce a stable prediction object.
- Never invent missing evidence or recalculate chart facts.

The composer is deterministic where possible. Any ranking/selection policy is versioned and tested.

### 5.7 Explanation domain

- Build minimal evidence-grounded prompt context.
- Apply locale and terminology instructions.
- Generate user-facing prose.
- Validate referenced rule/fact/source IDs.
- Validate output schema and safety constraints.
- Store model, provider, prompt version, usage, cost and status.

Pass only the context needed to explain the structured result. Avoid unnecessary raw birth details.

## 6. Data flow and orchestration

### 6.1 Birth chart calculation
1. Authenticate request and derive account ownership.
2. Validate profile access and consent.
3. Load immutable birth-profile version and calculation profile.
4. Normalize local time, timezone, DST and coordinates.
5. Create calculation run in pending state.
6. Call ephemeris adapter and calculation modules.
7. Validate output and build chart facts.
8. Persist calculation snapshot, facts, warnings and result hash.
9. Mark run completed or failed with structured error code.
10. Return calculation ID and warnings/availability summary.

### 6.2 Prediction evaluation
1. Authorize profile/calculation access.
2. Validate topic, period and locale.
3. Resolve which systems can run and the calculation profile for each.
4. Pin evaluator version and immutable knowledge release.
5. Load typed chart facts.
6. Evaluate rules and collect applied/skipped/conflicting/exception evidence.
7. Consolidate the system conclusions, then compose the structured prediction.
8. Persist interpretation and evidence links.
9. Optionally enqueue explanation generation.
10. Validate and store explanation separately.
11. Return status and consumer-safe content.

### 6.3 Ask Astro
- Classify question into supported intent/topic.
- Determine natal-chart or question-time Praśna workflow.
- Request missing context rather than silently inferring it.
- Run every approved system the question supports and consolidate the conclusions.
- Retrieve structured facts and evaluation evidence.
- Generate answer from evidence.
- Validate references and abstain when unsupported.
- Keep conversational context separate from calculation truth.

### 6.4 Knowledge release
1. Read source and rule candidate data.
2. Validate schema, IDs, references, status and rights metadata.
3. Validate source passage references.
4. Run rule-level unit and regression tests.
5. Require authorized reviewer approval.
6. Build immutable release manifest and checksums.
7. Publish release as eligible for runtime use.
8. Pin a release for each evaluation; historical evaluations retain original release ID.

## 7. Canonical contracts

### Calculation request
- Subject/profile reference and input version.
- Local birth date/time or Praśna timestamp.
- Time precision and uncertainty.
- IANA timezone and DST fold.
- Coordinates and location provenance.
- Calculation profile ID/version.
- Requested calculation capabilities.

### Calculation result
- Calculation ID and status.
- Normalized input snapshot reference.
- Engine and ephemeris provider/version.
- Calculation profile snapshot.
- Planetary and derived chart facts.
- Warnings and unavailable components.
- Canonical result hash.

### Evaluation result
- Evaluation ID.
- System and evaluator version.
- Knowledge release ID.
- Topic and period.
- Applied rules and evidence.
- Skipped rules with reason.
- Exceptions and conflicts.
- Conclusion candidates.
- Limitations and abstention status.

### Prediction object
- Prediction ID, subject and topic.
- Time window and timezone semantics.
- Consumer summary.
- Supporting/cautionary factors.
- Timing indicators.
- Uncertainty and limitations.
- Per-system conclusion with calculation, evaluator and release references.
- Agreement label and consolidation policy version.
- Explanation reference and validation state.

Use versioned Pydantic schemas and JSON Schema for shared contracts.

## 8. Persistence and versioning

Existing schema foundations include charts, chart_calculations, chart_facts, knowledge_sources, knowledge_rules, knowledge_releases, interpretations, interpretation_rule_evidence, reports, ai_runs and audit_events.

Review and extend these rather than duplicating them.

Required behavior:
- Calculation input/settings snapshot is immutable.
- Calculation output is immutable after completion.
- Recalculation creates a new calculation record.
- Chart facts are scoped to a calculation.
- Published rule versions are immutable.
- Knowledge releases are immutable and checksummed.
- Interpretation references exact calculation, evaluator and release.
- AI explanation references exact interpretation, model and prompt version.
- Usage and audit events are append-only where applicable.

A database transaction must not depend on an external LLM call. Persist evaluation first; generate explanation asynchronously and update explanation status separately.

## 9. Proposed package layout

Adapt to existing repository layout rather than moving working code without review.

    services/api/app/
      domains/
        astronomy/
          contracts/
          time_location/
          ephemeris/
          positions/
          houses/
          nakshatra/
          divisional/
          dasha/
          transits/
          kp/
        chart_facts/
          models/
          builders/
          validation/
        knowledge/
          sources/
          concepts/
          rules/
          validation/
          review/
          releases/
          repository/
        interpretation/
          contracts/
          orchestration/
          parashari/
          kp/
          prashna/
          composition/
        explanation/
          providers/
          prompts/
          generation/
          citation_validation/
          safety/
      application/
      api/routes/
      workers/
      tests/
        golden/
        unit/
        integration/
        contract/
        regression/

## 10. API boundaries

Final contracts belong in api/API-SPECIFICATION.md.

| Endpoint | Responsibility |
|---|---|
| POST /api/v1/calculations | Submit chart calculation |
| GET /api/v1/calculations/{id} | Read calculation status/snapshot metadata |
| GET /api/v1/calculations/{id}/facts | Read normalized chart facts |
| POST /api/v1/predictions | Submit prediction evaluation |
| GET /api/v1/predictions/{id} | Read prediction and evidence summary |
| POST /api/v1/questions | Submit Ask Astro question |
| GET /api/v1/knowledge/releases | Read allowed release metadata |
| Admin-only knowledge APIs | Review/publish operations; never exposed to consumers |

Use idempotency keys for request submission where retries may create duplicate work. Asynchronous states: queued, running, completed, failed, needs_input and abstained.

## 11. Failure handling and idempotency

- Invalid input: field-specific validation error; no completed calculation.
- Ephemeris outage: bounded retry; preserve failed-run diagnostics.
- Unsupported provider date range: explicit unsupported status.
- Missing chart facts: evaluator records skipped rules and may abstain.
- Missing/invalid release: fail closed; never fall back to unreviewed rules.
- LLM outage: retain structured prediction and mark explanation pending/failed.
- Citation validation failure: reject or regenerate within bounded retry.
- Duplicate request: return existing operation/result within idempotency scope.
- Partial worker failure: retry idempotently and avoid duplicate evidence rows.

## 12. Security, privacy and tenancy

- Derive ownership from authenticated identity, never client-supplied owner IDs.
- Authorize every calculation, fact, prediction, report and conversation read.
- Apply PostgreSQL RLS and composite tenant constraints as defense in depth.
- Encrypt in transit and at rest.
- Redact birth details, coordinates and question content from ordinary logs.
- Audit privileged knowledge operations and sensitive user-data access.
- Use signed, expiring object URLs.
- Rate-limit costly calculation and LLM operations.
- Keep model-provider data minimised and consent-aware.
- Never cache personalized results across users.

## 13. Performance and scaling

Initial targets are hypotheses to benchmark:
- Common chart calculation p95 under 2 seconds after warm-up.
- Common read APIs p95 under 500 ms excluding external dependencies.
- Explanation generation asynchronous where provider latency varies.
- Cache only immutable non-personal shared artifacts, or strictly keyed calculations with complete settings and privacy controls.
- Scale workers independently from API.
- Track queue age, retries, provider latency, token usage and cost.

## 14. Testing strategy

### Astronomy
- Golden chart vectors from independently checked sources.
- Timezone, DST, leap day and historical timezone tests.
- Boundary tests for sign, house, nakṣatra, pāda and KP subdivisions.
- Retrograde, node mode, polar/high-latitude and provider-range cases.
- Documented floating-point tolerance policy.

### Knowledge
- Schema validation and duplicate ID checks.
- Invalid source references and rights-status tests.
- Rule condition type checking.
- Draft/unapproved rule exclusion.
- Positive, negative, exception and conflict tests.
- Release checksum and immutability tests.

### Evaluators and prediction
- Golden evaluation fixtures per system.
- Evidence completeness assertions.
- Cross-system isolation tests.
- All 64 consolidation cases, plus order-independence and single-system failure tests.
- Missing-fact abstention tests.
- Historical replay and release-pinning tests.

### AI explanation
- Output schema validation.
- Citation/reference validation.
- Unsupported-claim challenge set.
- Locale semantic review.
- Prompt/model regression tests.
- Provider outage and timeout tests.

### Security
- Cross-account access negative tests.
- RLS/composite ownership tests.
- PII log inspection.
- Admin knowledge permission tests.
- Idempotency and replay-abuse tests.

## 15. Operational telemetry

Capture:
- Calculation count, latency and failures by provider/version.
- Missing/uncertain input distribution.
- Fact availability and warnings.
- Evaluations by system/topic/release.
- Rule coverage, skip reasons and conflict rates.
- Abstention frequency and reasons.
- Explanation latency, token usage, cost and citation failure rate.
- Queue lag, retries and dead-letter volume.
- Release publication and rollback events.

Do not include raw birth-profile values or raw user questions as metric labels.

## 16. Architecture decisions requiring approval

| ID | Decision | Proposed position |
|---|---|---|
| ADR-01 | Deployment shape | Modular monolith plus worker |
| ADR-02 | Calculation truth | Deterministic code and explicit ephemeris adapter |
| ADR-03 | Knowledge execution | Declarative typed rules only |
| ADR-04 | Method separation | Independent Parāśari, KP and Praśna evaluators |
| ADR-05 | AI role | Explanation only; never calculation authority |
| ADR-06 | History | Immutable snapshots and pinned releases |
| ADR-07 | Async boundary | External AI and long-running jobs in worker |
| ADR-08 | Database | Extend existing PostgreSQL schema |
| ADR-09 | Ephemeris | Select after license and benchmark review |
| ADR-10 | Cross-system consolidation | Enabled: deterministic combination of separate conclusions; no rule mixing or numeric score |

## 17. Implementation sequence

1. Audit current code and data model; map existing components to these boundaries.
2. Approve calculation request/result contracts and calculation profile.
3. Implement and validate time/location normalization.
4. Implement ephemeris adapter and core chart calculations.
5. Build typed chart-facts contract and immutable persistence.
6. Establish golden calculation suite.
7. Build knowledge schemas, validators and immutable release pipeline.
8. Implement the Parāśari evaluator and a narrow approved rule pack.
9. Implement prediction composer and evidence persistence.
10. Add KP cusps and subdivisions, then the KP evaluator and rule pack.
11. Add question-time charts, then the Praśna evaluator and rule pack.
12. Implement consolidation.
13. Add AI explanation, citation validation and abstention.

## 18. Related documents

- [Core engine PRD](../product/CORE-PROCESSING-ENGINE-PRD.md)
- [Core engine features](../product/CORE-PROCESSING-ENGINE-FEATURES.md)
- [System architecture](SYSTEM-ARCHITECTURE.md)
- [Database design](DATABASE-DESIGN.md)
- [Knowledge and calculation governance](../product/KNOWLEDGE-AND-CALCULATION-GOVERNANCE.md)
- [Implementation roadmap](../delivery/IMPLEMENTATION-ROADMAP.md)
