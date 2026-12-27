# Astro Core Processing and Prediction Engine — Feature Catalogue

**Status:** Draft for feature and delivery review  
**Version:** 0.1  
**Companion specifications:** [Core Engine PRD](CORE-PROCESSING-ENGINE-PRD.md) · [Core Engine Architecture](../architecture/CORE-PROCESSING-ENGINE-ARCHITECTURE.md)

This catalogue decomposes the engine into capabilities, priorities, dependencies and testable outcomes. Priorities describe delivery order, not consumer plan entitlements.

## 1. Priority definitions

- **P0 — Foundation / first production slice:** required for a safe, reproducible initial prediction.
- **P1 — First expansion:** broadens topics, experience or evaluator coverage.
- **P2 — Advanced capability:** follows validation of foundational behavior.
- **Later:** explicitly outside the first core-engine release.

## 2. Feature map

| Workstream | P0 | P1 | P2 |
|---|---|---|---|
| Input/context | Birth validation, timezone/DST, location, precision, confirmed question time and place | Uncertainty refinement, place provenance | Rectification research only if approved |
| Calculation | Ephemeris adapter, positions, Lagna, signs, houses, nakṣatra/pāda, Vimśottarī, D9, KP 249 subdivisions, question chart | D10, transits | Additional vargas/daśās |
| Chart facts | Typed model, availability, provenance | Fact catalog expansion | Advanced fact graph |
| Knowledge | Source registry, rule schema, validation, approval, release | Review UI, conflict management, terminology tools | Assisted extraction/search |
| Evaluation | Evaluator contract, Parāśari, KP and Praśna evaluators, consolidation, evidence | More topics | KP horary |
| Prediction | Result schema, composer, periods, abstention | Timeline and multi-period predictions | Advanced personalization |
| AI | Grounded explanation, citation validation, locale contract, question classification | Ask Astro follow-up context, multilingual quality | Voice |
| Governance/ops | Version pinning, audit, golden tests, metrics | Replay, release comparison | Rule analytics/experimentation |

## 3. Detailed feature backlog

### A. Input, time and location

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| IN-01 | Birth input contract | P0 | Date, local time, precision, uncertainty, place and timezone | Invalid/incomplete inputs handled explicitly |
| IN-02 | IANA timezone resolver | P0 | Resolve local wall time using timezone database | UTC instant and timezone persisted |
| IN-03 | DST fold handling | P0 | Reject nonexistent times; require fold for ambiguous times | Both fold values covered by tests |
| IN-04 | Birth-time precision | P0 | Exact, rounded, approximate and unknown states | Unknown remains null; dependent outputs limited |
| IN-05 | Location normalization | P0 | Coordinates, place label and coordinate provenance | Invalid coordinates rejected |
| IN-06 | Calculation profile selection | P0 | Resolve explicit versioned settings | Exact profile snapshot recorded |
| IN-07 | Input revision history | P1 | Corrected details create new profile/calculation versions | Prior calculations unchanged |
| IN-08 | Uncertainty propagation | P1 | Represent time uncertainty and affected fact availability | Affected outputs flagged |
| IN-10 | Question context | P0 | Question, topic, confirmed time, timezone and place for Praśna | Server time and account location are never substituted |
| IN-11 | Adult-only profiles | P0 | Decline accounts and birth profiles for people under 18 at launch | Under-18 birth dates rejected without being stored |
| IN-09 | Rectification workflow | Later | Potential future birth-time rectification research | Excluded from initial consumer promise |

### B. Astronomical calculation engine

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| CAL-01 | Ephemeris provider interface | P0 | Provider-neutral astronomy adapter | Provider replaceable behind stable contract |
| CAL-02 | Provider/license assessment | P0 | Accuracy, date range, deployment and commercial rights | Written decision before production |
| CAL-03 | Planetary positions | P0 | Supported graha longitude, latitude, speed and state | Golden vectors and tolerances pass |
| CAL-04 | Zodiac and ayanāṃśa | P0 | Explicit zodiac and ayanāṃśa settings | Settings and algorithm version persisted |
| CAL-05 | Lagna/Ascendant | P0 | Calculate when inputs permit | Boundary and unknown-time behavior tested |
| CAL-06 | Rāśi placement | P0 | Derive sign placement | Boundary tests pass |
| CAL-07 | House/bhāva/cusp | P0 | Implement approved convention(s) | Convention explicit; unsupported combinations rejected |
| CAL-08 | Nakṣatra and pāda | P0 | Derive from longitude | Exact boundary tests pass |
| CAL-09 | Node mode | P0 | True/mean node selection | Mode persisted and tested |
| CAL-10 | Vimśottarī daśā | P0 | Balance, sequence and period dates | Golden vectors and boundary tests pass |
| CAL-11 | Divisional chart D9 | P0 | Navāṃśa calculation; needed by the cleared Parāśari career source | Independently verified examples pass |
| CAL-12 | Divisional chart D10 | P1 | Daśāṃśa calculation | Independently verified examples pass |
| CAL-13 | Transit engine | P1 | Current/future transit facts | Timezone and period boundaries explicit |
| CAL-14 | Additional vargas | P2 | Expand divisional chart coverage | Each has separate algorithm tests |
| CAL-15 | Additional daśā systems | P2 | Add methods after method-specific review | Each system independently versioned/tested |
| CAL-16 | KP cusps and 249 subdivisions | P0 | KP cusps, and algorithmic star/sub-lord/sub-sub-lord boundaries using applicable Vimśottarī proportions | Exact arc-boundary tests; no hand-rounded table as authority |
| CAL-17 | Question chart | P0 | Chart for the confirmed question time and place under the Praśna profile | Independently verified examples pass |

### C. Chart facts and provenance

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| FACT-01 | Typed chart-fact schema | P0 | Fact type, value, units, status and provenance | Malformed facts rejected |
| FACT-02 | Fact builder | P0 | Convert calculation output to normalized fact set | Stable facts for same calculation version |
| FACT-03 | Fact availability states | P0 | Available, unavailable, uncertain, unsupported | Missing values are not zero/false |
| FACT-04 | Calculation snapshot | P0 | Immutable input, settings, versions, warnings and hash | Recalculation creates new snapshot |
| FACT-05 | Result hash | P0 | Canonical serialization and hash | Identical calculation yields same hash |
| FACT-06 | Replay metadata | P1 | Preserve dependencies for historical reproduction | Replay never overwrites original |
| FACT-07 | Fact lineage graph | P2 | Trace derived facts to inputs and algorithms | Internal lineage inspection available |

### D. Knowledge corpus and rule governance

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| KB-01 | Source registry | P0 | Bibliography, language, edition, rights and checksum | Source records uniquely validated |
| KB-02 | Page/verse references | P0 | Page-level and passage-level provenance | Every production rule has verified passage |
| KB-03 | Corpus quality status | P0 | Verified, needs review, unusable, not reviewed | Unverified passages cannot support production rules |
| KB-04 | Concept registry | P0 | Stable canonical IDs and terminology | Localization does not change identity |
| KB-05 | Rule schema | P0 | Typed conditions, required facts, interpretation, exceptions/conflicts | Schema and type validation pass |
| KB-06 | Rule lifecycle | P0 | Draft → source verified → reviewed → tested → approved → published | Invalid transitions rejected |
| KB-07 | Rule test fixtures | P0 | Positive, negative, boundary and exception examples | Approval requires required tests |
| KB-08 | Immutable release | P0 | Checksummed manifest and release version | Published release cannot be mutated |
| KB-09 | Runtime release pinning | P0 | Evaluations load a specific published release | Historical result retains release ID |
| KB-10 | Conflict registry | P1 | Preserve school/edition differences | Conflicts remain visible |
| KB-11 | Review console | P1 | Internal UI for passage, rule, tests and approval | Reviewer actions permissioned/audited |
| KB-12 | AI-assisted candidate extraction | P2 | Suggest concepts/rules from permitted passages | Suggestions remain draft |
| KB-13 | Knowledge search | P2 | Search source passages and approved concepts | Respects rights, status and access |
| KB-14 | Rights workflow | P0 | Public-domain/licensed/restricted/unknown status | Unknown/restricted sources excluded from commercial publication |

### E. Interpretation evaluators

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| EV-01 | Evaluator contract | P0 | Common input/output interface and version metadata | Contract tests pass |
| EV-02 | Rule repository | P0 | Load validated rules from pinned release | Draft rules unavailable in production |
| EV-03 | Condition evaluator | P0 | Constrained typed predicates over chart facts | Unsupported operators/paths rejected |
| EV-04 | Evidence collection | P0 | Applied/skipped rules and fact/source links | Every conclusion has evidence references |
| EV-05 | Exception handling | P0 | Evaluate rule exceptions and applicability | Exception reason persisted |
| EV-06 | Conflict representation | P0 | Preserve contradictory indicators | Conflicts not silently discarded |
| EV-07 | Abstention | P0 | No conclusion when evidence insufficient | Reason and missing requirements returned |
| EV-08 | Launch topic pack | P0 | One bounded topic supported by all three systems | Approved rule fixtures pass for each system |
| EV-09 | Parāśari evaluator | P0 | Independent Parāśari semantics and rules; built first | No KP/Praśna rule leakage |
| EV-10 | KP evaluator | P0 | Independent KP semantics and KP-specific facts; built second | KP golden cases pass |
| EV-11 | Praśna evaluator | P0 | Question-time chart and method-specific rules; built third | Requires confirmed timestamp/location |
| EV-12 | Consolidated prediction | P0 | Combine the three conclusions using the [consolidated prediction policy](CONSOLIDATED-PREDICTION-POLICY.md) | All 64 conclusion combinations return the expected label and outcome |

All three evaluators are needed for the public launch. They are built and approved one at a time, in the order shown.

### F. Prediction composition and timing

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| PRED-01 | Prediction contract | P0 | Topic, period, summary, factors, limitations and provenance | Schema and contract tests pass |
| PRED-02 | Topic taxonomy | P0 | Canonical career/relationship/education/general-life IDs | Locale-independent IDs |
| PRED-03 | Time-window model | P0 | Explicit start/end and timezone semantics | Boundary/display tests pass |
| PRED-04 | Factor grouping | P0 | Supporting, cautionary and timing factors | Every factor maps to evaluator evidence |
| PRED-05 | Deterministic composition | P0 | Versioned presentation rules | Same evidence/version yields same structure |
| PRED-06 | Uncertainty and limitations | P0 | Data precision and interpretive limitations | Missing/approximate inputs represented |
| PRED-07 | Prediction history | P0 | Preserve prior results and versions | New releases do not rewrite old results |
| PRED-08 | Daily/weekly/monthly periods | P1 | Periodic prediction generation | User timezone and refresh rules defined |
| PRED-09 | Life timeline | P1 | Upcoming periods and event windows | Every entry traces to evidence |
| PRED-10 | Multi-topic report assembly | P2 | Combine separately evaluated topics | Topic provenance remains separate |

### G. AI explanation and Ask Astro

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| AI-01 | Provider abstraction | P0 | Switchable LLM provider/model interface | Provider changes do not affect evaluators |
| AI-02 | Evidence context builder | P0 | Supply relevant facts, conclusions and approved sources | Prompt cannot author rules |
| AI-03 | Explanation generation | P0 | Concise, balanced consumer narrative | Output conforms to schema |
| AI-04 | Citation validation | P0 | Validate rule/fact/source IDs against supplied evidence | Invalid references rejected |
| AI-05 | Unsupported claim checks | P0 | Detect claims not grounded in evidence | Failing explanation rejected/regenerated |
| AI-06 | Abstention response | P0 | Explain insufficient evidence | No fabricated conclusion |
| AI-07 | Locale control | P0 | Generate in selected language | Meaning/evidence preserved |
| AI-08 | Prompt/model versioning | P0 | Persist provider, model, prompt and settings | Explanation traceable |
| AI-09 | Question classification | P0 | Route to supported topic/workflow | Ambiguous/unsupported questions ask or abstain |
| AI-10 | Conversational context | P1 | Carry relevant prior context with consent | Context cannot override evidence |
| AI-11 | Explanation regeneration | P1 | Regenerate language without re-evaluating chart | Prediction/evidence references unchanged |
| AI-12 | Voice explanation | P2 | Spoken output for supported languages | Separate accessibility/safety review |

### H. APIs, operations and governance

| ID | Feature | Priority | Description | Acceptance outcome |
|---|---|---:|---|---|
| OPS-01 | Calculation API | P0 | Submit/retrieve calculation runs | Ownership, idempotency and status tests pass |
| OPS-02 | Prediction API | P0 | Submit/retrieve structured predictions | Evidence and provenance included |
| OPS-03 | Async job model | P0 | Queue, retry, status and failure semantics | Duplicate jobs do not duplicate results |
| OPS-04 | Authorization | P0 | Account/profile access checks | Cross-account negative tests pass |
| OPS-05 | Audit trail | P0 | Sensitive reads and knowledge admin actions | Audit events protected and queryable |
| OPS-06 | Structured telemetry | P0 | Latency, errors, release IDs and cost | No PII in metric labels/logs |
| OPS-07 | Golden test harness | P0 | Reusable calculation/evaluation fixtures | CI blocks regression |
| OPS-08 | Replay console | P1 | Inspect/replay historical processing | Original outputs immutable |
| OPS-09 | Release comparison | P1 | Compare rule/evaluation output between releases | Changed rules/outcomes identifiable |
| OPS-10 | Admin controls | P1 | Enable/disable evaluator and release by environment | Changes permissioned/audited |
| OPS-11 | Cost controls | P1 | Usage budgets, rate limits and model routing | Cost limits do not alter deterministic results |
| OPS-12 | Disaster recovery | P1 | Backups, restore and retention tests | Restore drill documented and successful |

## 4. Recommended delivery epics

| Epic | Features | Dependency | Exit gate |
|---|---|---|---|
| E0 — Audit and contracts | Existing code audit, IN-01..06, IN-10..11, CAL-01..02, FACT-01, OPS-04, OPS-07 | None | Contracts, test harness and provider decision documented |
| E1 — Core chart | CAL-03..11, FACT-02..05, OPS-01, OPS-03 | E0 | Golden chart tests pass, including D9 |
| E2 — Knowledge foundation | KB-01..09, KB-14 | Source quality audit | Validated immutable release published |
| E3 — Parāśari evaluator | EV-01..09, PRED-01..07 | E1 + E2 | Evidence-backed Parāśari career conclusion passes |
| E4 — KP evaluator | CAL-16, EV-10 | E3 + cleared KP source | KP career conclusion passes |
| E5 — Praśna evaluator | CAL-17, EV-11 | E3 + cleared Praśna source | Praśna career conclusion passes |
| E6 — Consolidated launch | EV-12, AI-01..09, OPS-02, OPS-05..06 | E4 + E5 | End-to-end consolidated prediction with grounded explanation |
| E7 — First expansion | CAL-12..13, PRED-08..09, AI-10..11, IN-07..08, FACT-06, KB-10..11, OPS-08..12 | E6 | Daily outlook and additional topics pass validation |
| E8 — Advanced methods | CAL-14..15, PRED-10, AI-12, FACT-07, KB-12..13 | E7 | Advanced capabilities independently approved |

E4 and E5 can run in parallel. Sourcing for both should start during E0, because rights and expert review take longest.

## 5. First release acceptance checklist

- [ ] Existing implementation audited; no duplicate calculation code created.
- [ ] Calculation profile and input contracts approved.
- [ ] Ephemeris licensing and deployment rights reviewed.
- [ ] Timezone/DST and unknown-time behavior tested.
- [ ] Golden calculation vectors approved.
- [ ] Chart facts typed, versioned and traceable.
- [ ] Knowledge corpus quality and rights statuses recorded.
- [ ] Launch-topic rule packs for Parāśari, KP and Praśna source-verified, reviewed and tested.
- [ ] Consolidation passes all policy cases and always shows disagreement.
- [ ] Under-18 accounts and profiles declined.
- [ ] Production release contains approved rules only.
- [ ] Evaluator emits applied/skipped/conflicting evidence.
- [ ] Prediction composer can abstain.
- [ ] AI explanation citations validated.
- [ ] Historical calculations and predictions immutable.
- [ ] Authorization, privacy and audit tests pass.
- [ ] Consumer language reviewed for balance and non-determinism.

## 6. Review questions

1. Is the draft consolidated prediction policy approved by a reviewer for each system?
2. Is career the right launch topic?
3. Which calculation profile should be the initial default, and what should consumers see?
4. Which ephemeris provider is commercially and technically acceptable?
5. Which source editions/passages can legally support commercial rule packs?
6. Who is accountable domain reviewer for each tradition?
7. Should consumers see a method name by default or only in Astrology Details?
8. What is the policy for unknown/approximate birth time by topic?
9. Which topics should be excluded from AI-generated astrology responses?
10. What measurable evidence is required before a rule pack is production-ready?

## 7. Related documents

- [Core engine PRD](CORE-PROCESSING-ENGINE-PRD.md)
- [Core engine architecture](../architecture/CORE-PROCESSING-ENGINE-ARCHITECTURE.md)
- [Existing feature catalogue](FEATURE-CATALOG.md)
- [Knowledge and calculation governance](KNOWLEDGE-AND-CALCULATION-GOVERNANCE.md)
- [Implementation roadmap](../delivery/IMPLEMENTATION-ROADMAP.md)
