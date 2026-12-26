# Astro API Specification

Base path: /api/v1. HTTPS JSON REST. OpenAPI 3.1 generated from FastAPI models. Authentication via OIDC/OAuth2 bearer tokens. UUID identifiers; RFC 3339 timestamps; BCP 47 locale tags.

## API rules
- Identity comes from authenticated subject.
- Workspace path is not proof of access; verify membership and role.
- Every tenant query includes workspace scope.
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

## Identity and workspaces
- GET /me
- PATCH /me
- GET /workspaces
- POST /workspaces
- GET /workspaces/{workspace_id}
- PATCH /workspaces/{workspace_id}
- GET /workspaces/{workspace_id}/members
- POST /workspaces/{workspace_id}/invitations
- PATCH /workspaces/{workspace_id}/members/{member_id}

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

## Professional workflow
- GET/POST /workspaces/{w}/consultations
- GET/PATCH /workspaces/{w}/consultations/{id}
- POST /workspaces/{w}/reports
- GET /workspaces/{w}/reports/{id}
- GET /workspaces/{w}/reports/{id}/download
- POST /workspaces/{w}/reports/{id}/shares
- DELETE /workspaces/{w}/reports/{id}/shares/{share_id}

Report generation is asynchronous; downloads use short-lived signed URLs.

## Knowledge and AI
- GET /knowledge/releases
- GET /knowledge/concepts?q=...
- GET /knowledge/rules/{rule_id}
- GET /knowledge/sources/{source_id}
- POST /workspaces/{w}/ai/answers
- GET /workspaces/{w}/ai/runs/{id}

AI request references calculation/interpretation IDs rather than repeating birth details. Response includes answer, citations, evidence IDs, missing evidence, model/prompt metadata and disclaimer.

## SaaS
- GET /plans
- GET /workspaces/{w}/subscription
- POST /workspaces/{w}/subscription/checkout
- POST /workspaces/{w}/subscription/portal
- GET /workspaces/{w}/usage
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
