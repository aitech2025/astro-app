# Astro API Specification

Base path: /api/v1. HTTPS JSON REST. OpenAPI 3.1 generated from FastAPI models. Authentication via OIDC/OAuth2 bearer tokens. UUID identifiers; RFC 3339 timestamps; BCP 47 locale tags.

## API rules
- Identity comes from authenticated subject.
- B2C MVP provisions one personal workspace per consumer account; workspace IDs are internal ownership boundaries, not a user-facing professional concept.
- Verify ownership of the personal workspace on every request.
- Every account-owned query includes workspace scope.
- Workspace invitations, team membership and professional roles are deferred.
- Use Idempotency-Key for retryable writes and If-Match/resource versions for concurrent edits.
- Long-running operations return 202 and a job resource.
- Return stable error codes and request IDs.
- Never expose copyrighted text beyond permitted rights.

## Common error
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Birth time is incomplete for this calculation.",
    "details": [{"field": "birth_time", "reason": "required_for_this_chart"}],
    "request_id": "uuid"
  }
}

## Identity and personal account
- GET /me
- PATCH /me
- GET /me/workspace

The API may retain workspace identifiers internally for data isolation. Consumer clients do not create or manage professional workspaces in the MVP.

## People and birth profiles
- GET/POST /workspaces/{w}/people
- GET/PATCH /workspaces/{w}/people/{person_id}
- POST /workspaces/{w}/people/{person_id}/birth-profiles
- GET/PATCH /workspaces/{w}/birth-profiles/{id}
- POST /workspaces/{w}/birth-profiles/{id}/access-grants
- DELETE /workspaces/{w}/birth-profiles/{id}/access-grants/{grant_id}

Birth profile request fields: birth_date, local_birth_time, time_precision, time_uncertainty_minutes, place.label, latitude, longitude, iana_timezone, input_provenance.

## Calculations and charts
- GET /calculation-profiles
- POST /calculation-profiles
- POST /workspaces/{w}/charts
- POST /workspaces/{w}/charts/{id}/calculations
- GET /workspaces/{w}/charts/{id}
- GET /workspaces/{w}/calculations/{id}
- GET /workspaces/{w}/calculations/{id}/facts
- GET /workspaces/{w}/calculations/{id}/dashas
- GET /workspaces/{w}/calculations/{id}/divisional-charts

Calculation request: birth_profile_id, calculation_profile_id, chart_type, requested_outputs. Response includes immutable settings, engine/ephemeris versions, placements, houses/cusps, divisional charts, warnings and result hash.

## Interpretation
- POST /workspaces/{w}/interpretations
- GET /workspaces/{w}/interpretations/{id}
- POST /workspaces/{w}/interpretations/compare

Request: calculation_id, system (parashari|kp|prashna), domain, knowledge_release, locale. Compare returns independent results per system and must not combine rule sets.

### Consolidated predictions (planned)
- POST /workspaces/{w}/predictions
- GET /workspaces/{w}/predictions/{id}

Request: birth_profile_id, topic, period, locale, and question_id when a question was asked. Returns 202 and a job. The result contains outcome, agreement_label, systems_used, shared_windows, policy_version and a system_results entry for each system, including any that abstained and why. See the [consolidated prediction policy](../product/CONSOLIDATED-PREDICTION-POLICY.md).

## KP
- GET /kp/subdivisions?configuration=...
- GET /workspaces/{w}/calculations/{id}/kp/cusps
- GET /workspaces/{w}/calculations/{id}/kp/significators

Subdivision response includes exact arc boundaries, sequence, method, precision and algorithm version. Do not use rounded manually transcribed tables as authority.

## Praśna
- POST /workspaces/{w}/questions
- GET /workspaces/{w}/questions/{id}
- POST /workspaces/{w}/questions/{id}/revisions
- POST /workspaces/{w}/questions/{id}/chart
- POST /workspaces/{w}/questions/{id}/interpretations

Require confirmed query timestamp, timezone, coordinates, question category and method settings.

## Consumer reports
- POST /me/reports
- GET /me/reports
- GET /me/reports/{id}
- GET /me/reports/{id}/download
- POST /me/reports/{id}/shares
- DELETE /me/reports/{id}/shares/{share_id}

Report generation is asynchronous; downloads use short-lived signed URLs. Consultation and professional CRM endpoints are deferred.

## Knowledge and AI
- GET /knowledge/releases
- GET /knowledge/concepts?q=...
- GET /knowledge/rules/{rule_id}
- GET /knowledge/sources/{source_id}
- POST /workspaces/{w}/ai/answers
- GET /workspaces/{w}/ai/runs/{id}

AI request references calculation/interpretation IDs rather than repeating birth details. Response includes answer, citations, evidence IDs, missing evidence, model/prompt metadata and disclaimer.

## Consumer SaaS
- GET /plans
- GET /me/subscription
- POST /me/subscription/checkout
- POST /me/subscription/portal
- GET /me/usage
- POST /webhooks/billing/{provider}

Webhook signatures must be verified; provider event IDs are stored and processed idempotently.

## Jobs, localization and data rights
- GET /jobs/{id}
- GET /locales
- GET /terminology?locale=...
- GET /workspaces/{w}/audit-events
- POST /workspaces/{w}/data-export
- DELETE /workspaces/{w}/people/{id}

## Status codes
200 success; 201 created; 202 async job; 204 revoked/deleted; 400 malformed; 401 unauthenticated; 403 denied; 404 absent or concealed; 409 conflict; 422 semantic validation; 429 quota/rate; 500 generic error with request ID.

Mobile clients must tolerate additive response fields. Breaking changes require a new API version or documented migration and deprecation window.
