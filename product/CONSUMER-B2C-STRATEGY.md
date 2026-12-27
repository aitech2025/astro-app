# Astro Consumer-First B2C Product Strategy

Status: Approved product direction baseline v1.0

## Executive decision
Astro launches as a mass-market consumer astrology product with premium subscription upsell. Its default experience is simple, personalised and prediction-first. The product combines conversational AI guidance with structured predictions and reports. There will be no astrologer consultation marketplace or live consultations at launch.

**Positioning:** Your life. Your questions. Your cosmic guidance.

**Consumer promise:** Personalised astrology that is easy to understand, available in your language and useful to explore. Users see predictions first; an optional Astrology Details view reveals the methods and evidence for those who want depth.

## Target market
- Primary geography for initial validation: India.
- Initial languages: English, Hindi and Telugu.
- Audience: broad consumer market, from astrology-curious users to regular horoscope and kundli users.
- Monetisation: free daily engagement, premium subscriptions and optional one-time reports.
- Channels: responsive web experience, followed by native mobile applications.
- Competitive frame: AstroSage's breadth and distribution, AstroTalk's consumer engagement and monetisation, with Astro differentiated by personalised AI-led self-service guidance rather than consultations.

## Product experience
Five primary destinations:
1. Home — latest consolidated prediction and highlights; daily outlook when released.
2. Predictions — daily/weekly/monthly/yearly and topic-based insights.
3. Ask Astro — conversational chart-grounded assistant.
4. Compatibility — relationship insights and matching.
5. Profile — birth/family profiles, saved content, subscription, privacy and settings.

Technical details are not a primary navigation destination. Each prediction or answer may expose an optional **Astrology Details** tab/panel.

## Product pillars
### 1. Personalised everyday guidance
Daily, weekly, monthly and annual outlooks across career, relationships, marriage, money, family, education, personal growth and wellbeing themes.

### 2. Ask Astro
Natural-language questions with follow-up conversation. The assistant answers in the user's selected language and uses structured chart/evaluator evidence. It distinguishes birth-chart analysis from Praśna and abstains when a question is unsupported.

### 3. Life timeline
A navigable view of relevant upcoming and past periods, with date ranges, balanced explanations and links to supporting predictions.

### 4. Compatibility
Two-profile relationship insights, strengths and areas for understanding, with optional traditional matching details and consent safeguards.

### 5. Personal reports
Life overview, career, relationship and annual reports, with preview, clear pricing and privacy-controlled sharing.

### 6. Optional Astrology Details
Expose method, chart factors, calculation settings, approved rules and source references for interested users. Keep each system distinct and labelled.

## Internal system strategy
Parāśari, KP and Praśna remain independent calculation/evaluation engines. The consumer does not select a practice by default. Astro runs every system the question supports and consolidates their conclusions into one prediction, following the [consolidated prediction policy](CONSOLIDATED-PREDICTION-POLICY.md). Rule sets are never mixed, and each system's result stays visible in Astrology Details. AI narrates structured results; it does not calculate astronomical facts or invent rules.

## Competitive differentiation
- One consolidated answer from three systems, showing where they agree and differ.
- More personalised than a generic zodiac horoscope.
- Simpler than a technical kundli application.
- Conversational plus structured: answers and durable reports.
- Technical transparency available on demand.
- Strong regional-language experience.
- Reproducible, source-governed prediction engine.
- No consultation marketplace complexity at launch.

## Signature features and priorities
| Feature | Priority | Release intent |
|---|---|---|
| Consolidated prediction | P0 | Signature feature: three systems, one answer |
| Personalised My Day | P1 | First daily retention loop, after transits |
| Ask Astro | P0 | Core conversational differentiator |
| Prediction topic hubs | P0/P1 | One topic at launch; relationships, money, family, education next |
| Astrology Details | P0 | Optional transparency on predictions |
| Saved insights and chat history | P0 | Continuity and retention |
| Personal life/career report | P1 | Premium conversion |
| Life timeline | P1 | Premium depth and repeat engagement |
| Compatibility | P1 | Shareable acquisition and paid report |
| Personalised notifications | P1 | Opt-in retention |
| Voice assistant | P2 | Regional-language accessibility |
| Muhurta / Best Time Finder | P2 | Expansion after core quality |
| Family profiles | P2 | Household expansion |

## B2C monetisation hypotheses
- Free / Explorer: ₹0; basic profile, one full consolidated prediction at launch, daily overview once released, and limited Ask Astro.
- Astro Plus: proposed ₹149/month; expanded predictions and more AI credits.
- Astro Premium: proposed ₹299/month; premium topics, life timeline, reports, compatibility and higher usage.
- Annual Premium: proposed ₹2,990/year.
- One-time report purchases for selected life, career, annual and compatibility reports.

Prices are hypotheses for India-market testing, not validated market averages. Validate through interviews, price experiments, retention and AI unit economics. Keep entitlements configurable.

## Growth strategy
1. Habit loop: useful personalised daily outlooks, with user-controlled notifications.
2. Question loop: Ask Astro encourages return visits for new life questions.
3. Sharing loop: privacy-controlled compatibility and personal reports.
4. Household loop: optional family profiles and invitations.
5. Search loop: indexable educational and general astrology content; never expose private birth profiles or personalised results.

Avoid fear-based notifications, deterministic predictions, spam and dark patterns.

## MVP scope
- Responsive web onboarding and account.
- Birth profile with accurate place/timezone and uncertainty support.
- Verified core chart calculation.
- Narrow reviewed prediction domains.
- Consolidated prediction from Parāśari, KP and Praśna.
- Ask Astro grounded in evaluator output.
- Optional Astrology Details.
- Saved predictions and conversation history.
- One high-quality personal report.
- Free and premium entitlement model; billing can begin in test mode.
- English UI, Hindi/Telugu-ready architecture and pilot flows.

## Roadmap order
1. Repository audit and consumer journey design.
2. Onboarding, profile and timezone accuracy.
3. Deterministic calculation foundation.
4. Source-governed rule packs and prediction result model.
5. Parāśari, KP and Praśna evaluators, then consolidation.
6. Ask Astro, home and optional technical details.
7. Saved history and premium reports.
8. Subscription, credits and billing.
9. Daily outlook, then compatibility and life timeline.
10. Localization, mobile and growth experiments.

## Success metrics
- Onboarding and birth-profile completion.
- Time to first useful personalised prediction.
- D1/D7/D30 retention.
- Weekly active users and daily prediction engagement.
- Ask Astro usage and answer helpfulness.
- Free-to-paid conversion and paid subscriber retention.
- Report purchase/attach rate.
- AI cost per active user and per paid subscriber.
- Prediction provenance completeness and calculation reproducibility.
- Notification opt-out, complaint and privacy incident rates.

## Guardrails
Astrology is a traditional interpretive practice, not scientifically established forecasting. Never promise outcomes or provide medical diagnosis, legal advice or investment advice. Preserve uncertainty, show method/evidence on request, protect birth and relationship data, and abstain when evidence is insufficient.
