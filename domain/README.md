# Domain modules

The domain layer is reserved for deterministic calculation and interpretation logic. Keep pure calculation functions separate from persistence, HTTP and AI provider code.

Planned boundaries:
- astronomy — time/location normalization and ephemeris adapter.
- parashari — Parāśari-specific chart factors and evaluators.
- kp — KP-specific cusp, sub-lord and significator calculations/evaluators.
- prashna — question-time chart and Praśna-specific evaluators.
- interpretation-core — shared typed evidence/result contracts only; never shared judgment rules.

No production prediction should be enabled until its calculation and knowledge rule pack has source provenance, expert review and golden regression tests.
