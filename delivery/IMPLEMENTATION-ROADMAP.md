# Astro Implementation Roadmap

Planning baseline: two-week iterations; estimates are sequencing guidance, not delivery commitments.

## Phase 0 — Repository and engineering foundation
- Inspect existing code and corpus; preserve knowledge content.
- Establish monorepo layout, architecture decisions, threat model and data classification.
- Add CI for format, lint, types, tests, schema validation and security scans.
- Set up local/staging environments, secrets and migrations.
Exit: reproducible setup, green CI, knowledge corpus intact.

## Phase 1 — Identity, tenancy and UX foundation
- Authentication, user preferences and locale.
- Personal/professional workspaces, membership, invitations and RBAC.
- PostgreSQL RLS and cross-tenant negative tests.
- Web/mobile shells, navigation and design tokens.
- Consent and privacy settings.
Exit: users can switch workspaces; cross-tenant access is denied.

## Phase 2 — Calculation foundation
- Timezone/place normalization and time-precision model.
- Calculation profile and ephemeris adapter.
- Graha positions, Lagna, rāśi, bhāva/cusps, nakṣatra/pāda.
- Chart viewer, first divisional charts and daśā.
- Golden test vectors, result hashes and provenance.
Exit: deterministic repeatability, verified test vectors, ambiguity warnings.

## Phase 3 — KP and Praśna calculation
- Generate 249 subdivisions algorithmically with exact boundaries.
- Boundary/rounding/precision tests.
- KP cusps and significator facts.
- Praśna query capture and chart generation.
Exit: no manually rounded table as calculation authority; versioned methods.

## Phase 4 — Knowledge and interpretation
- Audit incoming corpus for OCR, duplicate material, edition, source and rights.
- Map to canonical source/concept/rule records.
- Schema validation, source references and review lifecycle.
- Immutable knowledge release pipeline.
- Separate Parāśari, KP and Praśna evaluator interfaces.
- Narrow reviewed rule pack for selected domains.
Exit: every enabled rule has provenance, reviewer state and tests; unverified material cannot execute.

## Phase 5 — Professional workflows
- Client records, consent, birth profiles and access grants.
- Consultations, notes, reports, templates and PDF rendering.
- Revocable share links and audit.
Exit: end-to-end client-to-report workflow with isolation.

## Phase 6 — SaaS billing
- Plans, entitlements and usage ledger.
- Provider adapter, test checkout, webhooks and invoices.
- Quotas, billing portal and reconciliation.
Exit: server-side plan enforcement and replay-safe webhooks.

## Phase 7 — AI and localization
- Permission-aware retrieval over approved knowledge and chart evidence.
- Structured AI output and citation validation.
- Provider/model abstraction and cost controls.
- English baseline; Hindi/Telugu core flows; Sanskrit terminology.
- Human translation review.
Exit: no invalid citations; localized critical journeys reviewed.

## Phase 8 — Beta hardening and release
- Web/mobile E2E, accessibility and performance.
- Security/privacy review and penetration testing.
- Backup/restore and incident drills.
- App store privacy disclosures and release process.
- Pilot with consumers and professional astrologers.
Exit: release checklist signed and support/data rights workflows tested.

## First engineering epics
1. Repo audit, monorepo and CI.
2. Authentication, workspace and membership.
3. RLS and authorization.
4. Birth profile and timezone normalization.
5. Calculation profile and ephemeris adapter.
6. Calculation contract and chart viewer.
7. KP and Praśna adapters.
8. Knowledge ingestion and release.
9. Evaluator and evidence model.
10. Professional client/report workflow.

## Definition of done
Documented requirement/API; unit/integration/E2E tests; tenant and permission tests; accessibility/localization review; logs/metrics/audit; failure states; calculation/rule provenance; updated docs/migrations; no secrets or unreviewed copyrighted dumps.

## Risks
- Corpus completeness/authority: source audit and approved rules only.
- Ephemeris licensing: legal review before production choice.
- Calculation disputes: explicit versioned settings.
- Birth-time uncertainty: preserve precision and show limitations.
- Tenant leaks: RLS, composite keys and security tests.
- AI hallucinations: structured evidence, citation validation and abstention.
- Translation drift: canonical concept IDs and human review.
- Cost escalation: quotas, metering and model routing.

## Immediate next actions
1. Inspect current repository for existing app implementation before scaffolding.
2. Convert epics into issues.
3. Audit corpus and source rights.
4. Select ephemeris after licensing review.
5. Implement tenancy and calculation contracts before expanding predictions.
