# Contribution guide

## Before adding a rule
1. Identify exactly one system: `parashari`, `kp`, `prashna`, or `shared-foundation`.
2. Locate the source and verify its edition/translation and precise page or verse.
3. Record the rule in the JSON rule schema; add exceptions and scope limitations.
4. State whether the statement is textual, lineage-specific, modern convention or hypothesis.
5. Add tests for structured data and calculations where applicable.
6. Request review from a practitioner/researcher familiar with that system.

## Writing style
Use English explanations with Sanskrit terminology in IAST transliteration where practical. Give Devanāgarī forms where useful. Define transliteration variants. Avoid presenting contested terminology as universal.

## Case studies
Use anonymised or explicitly consented data. Record birth-time precision and source, location precision, chart settings, event evidence and analysis timestamp. Keep retrospective and prospective cases separate. Do not publish identifiable personal data without explicit permission.

## Pull-request checklist
- [ ] System and domain are explicit.
- [ ] Source citation is exact and rights status considered.
- [ ] Conditions, exceptions and counter-indications are included.
- [ ] No unsupported certainty or deterministic life claims.
- [ ] Tests and schema validation pass.
- [ ] Conflicts with existing rules are documented.
