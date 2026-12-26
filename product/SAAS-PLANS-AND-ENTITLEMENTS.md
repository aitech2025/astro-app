# Astro SaaS Plans and Entitlements

A subscription belongs to a workspace. Consumers subscribe through a personal workspace; astrologers subscribe through a professional workspace. A user may belong to multiple workspaces.

## Proposed tiers
- Explorer: limited profiles/charts and basic chart data.
- Personal Plus: additional profiles, saved analyses, reports and bounded AI usage.
- Professional Solo: client CRM, consultations, report builder, professional templates and higher quotas.
- Professional Team: seats, roles, shared clients, team templates, audit and pooled usage.
- Enterprise: custom seats, support, data controls, integrations and negotiated terms.

Do not finalize pricing or quotas until pilot interviews and usage measurement.

## Entitlement keys
profiles.max, charts.monthly, interpretations.monthly, ai.credits.monthly, reports.monthly, team.seats, clients.max, custom_report_templates, audit.retention_days, api.access, workspace.branding, priority_support.

## Metering
- Meter expensive operations rather than simple screen views.
- Usage event includes workspace, actor, feature, resource, quantity, unit and timestamp.
- Use workspace-scoped idempotency key.
- Historical usage is append-only; corrections are compensating events.
- UI shows usage and reset date; backend is authoritative.
- Prefer stable AI credits over raw token quotas for customer-facing plans.

## Lifecycle
Trial → Active → Past Due → Grace Period → Suspended/Cancelled.
Past-due behavior is explicit. Preserve data on cancellation and provide documented export/read-only grace. Verify webhook signatures and process provider event IDs idempotently.

## Provider abstraction
Define create customer, checkout, billing portal, cancel, change plan, verify webhook, fetch subscription and fetch invoice operations. Select provider after validating target countries, INR/international payments, recurring support, tax invoicing and app-store policy. Keep domain entitlements independent of provider product IDs.
