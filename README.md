# Astro — Vedic Astrology Knowledge Base

A source-traceable, English-first knowledge and software foundation for **Parāśari**, **Krishnamurti Paddhati (KP)** and **Praśna (Horary)** astrology.

> **Important:** Astrology is a traditional belief and interpretive practice; its predictive claims are not scientifically established. This repository is for study, documentation and software research, not medical, legal, financial or other professional advice.

## Project principles

1. **Keep systems distinct.** Parāśari, KP and Praśna have separate rule sets, assumptions and judgment workflows. Shared astronomical and calendrical foundations do not imply interchangeable interpretive rules.
2. **Trace every rule.** Record source, edition, page/verse, translator, interpretation status and exceptions. Unverified statements remain hypotheses.
3. **Separate calculation from interpretation.** Deterministic astronomical calculations must be testable independently from interpretive rules.
4. **Represent uncertainty.** Preserve birth-time precision, location, time zone, ayanāṃśa, house system and ephemeris provenance.
5. **Respect source rights.** Do not commit pirated scans, copyrighted book text, or substantial copyrighted translations. Store bibliographic metadata, lawful links and original notes/summaries. Add full texts only when their public-domain or licensed status is verified.

## Repository map

- `knowledge-base/foundations/` — shared Sanskrit terminology and astronomy/astrology concepts.
- `knowledge-base/parashari/` — Parāśari principles and workflows.
- `knowledge-base/kp/` — KP concepts and workflows.
- `knowledge-base/prashna/` — horary concepts and workflows.
- `knowledge-base/life-events/` — domain indexes; each system's judgment remains separate.
- `knowledge-base/classical-library/` — public-domain and openly licensed Vedic and Western texts, study notes and search data; [index](knowledge-base/classical-library/README.md).
- `knowledge-base/sources/` — bibliography and source verification register.
- `knowledge-base/case-studies/` — consented, provenance-rich research cases.
- `data/` — versioned reference data; derived values must state their generation method.
- `schemas/` — JSON Schemas for structured knowledge.
- `tests/` — validation and regression tests.

## Status

Initial curated scaffold (v0.1). The content is an original research framework, not a claim to reproduce any lineage's complete teaching. Detailed rules must be added only with source references and review.

## Getting started

Read [the specification](documentation/knowledge-base-specification.md), [source policy](documentation/source-policy.md), and [contribution guide](documentation/contribution-guide.md). See [the source register](knowledge-base/sources/source-register.yaml).

## Contributions

Propose corrections with exact source citations and identify the astrological system. Do not merge conflicting traditions into a single universal rule.
