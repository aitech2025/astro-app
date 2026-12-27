# Astro Knowledge and Calculation Governance

## Knowledge completeness
Corpus size is not proof of completeness, accuracy, licensing or approval. Only approved rules in a published release power default interpretations.

## Rule lifecycle
Draft → Source Verified → Expert Reviewed → Tested → Approved → Published.

Each rule includes stable ID, system, domain, classification, conditions, required chart facts, interpretation, limitations, exceptions, conflicts, source title/author/edition/page or verse/translator, rights status, reviewer, test cases, version and history.

## Source policy
- Store bibliographic metadata and lawful links.
- Full texts only when public-domain or licensed rights are verified for intended jurisdictions and use.
- OCR is a transcription aid, not authority.
- Record original language, translation, edition and page/verse alignment.
- Model-generated paraphrases are not primary citations.
- Preserve variant readings and school-specific differences.

## Calculation provenance
Every result records engine/version, ephemeris provider/version, zodiac type, ayanāṃśa and parameters, house/cusp convention, node mode, coordinates, IANA timezone, DST resolution, UTC instant, birth-time precision, divisional/daśā algorithm and KP subdivision algorithm where applicable.

Defaults are explicit and configurable. Never silently retroactively apply a new default.

## Calculation/interpretation/AI boundary
Deterministic calculation produces immutable facts. Rules consume those facts and return evidence. AI explains structured evidence. AI cannot create astronomical facts or alter rule logic.

## Consolidation boundary
Each system is governed separately. Consolidation combines conclusions under a versioned policy ([details](CONSOLIDATED-PREDICTION-POLICY.md)) and is deterministic. It never mixes rules or creates a probability.

## Reproducibility
Persist input/settings snapshots, engine versions, result hash and knowledge release. Historical reports remain tied to original snapshots.

## Publishing
CI validates schemas, source references, duplicate IDs, status transitions, rights metadata and tests. Publish checksummed immutable releases with changelog and rollback path. Runtime defaults to stable release.

## Research discipline
Case studies distinguish retrospective fit from prospective validation. Record time precision, provenance, settings, event dates, missing data and consent. Do not claim predictive validity without preregistered methodology, adequate sample and independent evaluation.
