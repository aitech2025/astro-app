# Knowledge-base specification

## Mission and boundaries
Astro is a structured, source-auditable corpus for learning and software-assisted study of three traditions: Parāśari Jyotiṣa, Krishnamurti Paddhati (KP), and Praśna. It is not a universal synthesis. The corpus distinguishes primary textual statements, lineage-specific teaching, modern interpretive conventions and hypotheses.

## Four logical layers
1. **Knowledge:** concepts, definitions, rules, exceptions, source citations and case studies.
2. **Calculation:** ephemeris, coordinate transformations, time handling, rāśi/bhāva placement, nakṣatra/pāda, divisional charts, daśā and KP cusp/sub divisions.
3. **Interpretation:** explicit rule evaluation with provenance and conflicting indications.
4. **Application:** domain-specific workflows for life-event questions; outputs explain uncertainty and do not replace professional advice.

## Shared foundations
Document grahas, rāśis, bhāvas, nakṣatras and pādas, lagna, aspects (dṛṣṭi), conjunction (yuti), planetary strength (bala), retrogression, combustion, dignity, pañcāṅga and time/location conventions. Mark which definitions vary by school or text.

## System separation
- Parāśari rules live only under parashari. Typical modules: graha/bhāva lordship, yogas, avasthās, vargas, ṣaḍbala, Vimśottarī daśā, gochara and synthesis.
- KP rules live only under kp. Typical modules: stellar theory, star lord, sub-lord, sub-sub-lord, cusp significators, planetary significators, ruling planets, event promise/denial and timing.
- Praśna rules live only under prashna. Typical modules: question admissibility/classification, query-specific houses, praśna lagna, relevant significators, judgment, timing and cautions. Different Praśna texts and schools must be separately attributed.

## Rule record
Every rule has a stable ID, system, domain, statement, conditions, interpretation, exceptions, source references, confidence/classification, review state, version and change history. No rule is publishable without provenance. Conflicting rules coexist as attributed alternatives until reviewed; do not silently resolve them.

## Research discipline
Separate retrospective fit from prospective validation. Record known-event dates, unknowns, time accuracy, calculation settings and whether the interpretation was made before or after the event. Avoid cherry-picking; document misses and ambiguous outcomes.

## Calculation settings
Every chart snapshot stores UTC timestamp, local civil time, IANA timezone, coordinates and geocoding source, DST resolution, ephemeris/library/version, zodiac mode, ayanāṃśa identifier/value, house/bhāva method, node model (true/mean), and precision. Ayanāṃśa and house conventions are configurable; Lahiri may be an initial software default but is not universal.

## KP subdivision data
Generate subdivisions from the adopted KP convention and exact arc boundaries using the Vimśottarī sequence/proportions. Store generator version, starting point, sequence, arc-minute/arc-second precision and boundary tests. Do not manually transcribe rounded diagrams as authoritative data.

## LLM integration
The language model may retrieve approved knowledge, call deterministic calculations, compare documented rules and explain citations. It must not invent a rule, fabricate a verse/page, treat an unverified hypothesis as established, or combine systems without an explicit cross-system comparison mode.

## Versioning
Use semantic versioning for schemas and tagged releases for corpus snapshots. Rule changes require source evidence, reviewer, rationale and regression review.
