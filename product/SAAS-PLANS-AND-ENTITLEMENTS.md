# Astro B2C Plans and Entitlements

Status: Proposed consumer pricing hypotheses; validate through interviews and checkout experiments.

Subscriptions belong to a personal consumer account. The launch model is freemium with premium subscription upsell and optional one-time report purchases. Do not launch professional workspace plans or consultation marketplace monetisation in the initial release.

## Proposed consumer plans
- **Free / Explorer — ₹0:** basic birth profile, one full consolidated prediction at launch, daily overview once released, limited saved history and a small monthly Ask Astro allowance.
- **Astro Plus — hypothesis ₹149/month:** expanded personalised predictions, weekly/monthly outlooks, more Ask Astro credits and additional saved history.
- **Astro Premium — hypothesis ₹299/month:** full prediction categories, life timeline, premium reports, compatibility insights and higher AI/report allowances.
- **Annual Premium — hypothesis ₹2,990/year:** 12 months of Premium for the price of 10, subject to price testing. The earlier ₹1,999 was only ₹211 more than 12 months of Plus, which would have undercut Plus.
- **One-time reports:** optional purchases for specific life, career, annual or compatibility reports.

These prices are initial India-market experiments, not validated willingness-to-pay or competitor price claims. Test annual discount, free limits and AI-credit packaging before committing.

## Entitlement keys
profiles.max, charts.monthly, predictions.daily, predictions.topic, predictions.extended_horizon, ai.credits.monthly, reports.monthly, reports.premium, compatibility.enabled, history.retention_days, astrology_details.enabled, share_links.enabled, family_profiles.max, notifications.personalized.

## Metering
- Meter expensive operations such as AI answers and generated premium reports, not ordinary screen views.
- Use stable customer-facing AI credits rather than raw token quotas.
- Usage event includes account, actor, feature, resource, quantity, unit and timestamp.
- Use account-scoped idempotency key.
- Historical usage is append-only; corrections are compensating events.
- UI shows usage and reset date; backend is authoritative.
- Never sell a prediction with a system removed: every plan gets the full three-system consolidation.
- Do not degrade core calculation correctness to enforce free-tier limits.

## Lifecycle
Free → Trial (optional) → Active → Past Due → Grace Period → Cancelled.
Past-due behavior is explicit. Preserve birth profiles, history and export access on cancellation. Verify webhook signatures and process provider event IDs idempotently.

## Provider abstraction
Define create customer, checkout, billing portal, cancel, change plan, verify webhook, fetch subscription and fetch invoice operations. Select provider after validating target countries, INR/international payments, recurring support, tax invoicing and app-store policy. Keep domain entitlements independent of provider product IDs.

## Pricing validation
- Interview consumer segments across language and age groups.
- Test willingness to pay for Ask Astro, reports and longer prediction horizons separately.
- Measure free-to-paid conversion, paid retention, AI cost per subscriber and report attach rate.
- Keep plan names, prices and quotas configurable; do not hard-code price assumptions in product logic.
