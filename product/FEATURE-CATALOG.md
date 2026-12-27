# Astro Consumer Feature Catalogue

Status: B2C mass-premium baseline
Priority definitions: P0 = launch-critical; P1 = post-MVP growth; P2 = later differentiation; Deferred = intentionally out of scope.

## 1. Product navigation

Primary navigation: **Home · Predictions · Ask Astro · Compatibility · Profile**.

"Astrology Details" is a contextual tab/panel on a prediction, answer or report—not a required top-level destination. Chart explorer is secondary under Profile.

## 2. Feature catalogue

| ID | Feature | Consumer value | Priority | Monetisation |
|---|---|---|---|---|
| F-001 | Low-friction signup and onboarding | Fast, understandable entry | P0 | Acquisition |
| F-002 | Language selection | Use Astro in a preferred language | P0 | Retention |
| F-003 | Birth profile and time precision | Personalise results responsibly | P0 | Foundation |
| F-004 | Place/timezone resolution | Correct time/location context | P0 | Foundation |
| F-005 | Personalised first insight | Deliver value immediately | P0 | Activation |
| F-006 | My Day / daily outlook | Reason to return daily | P1, first after launch | Free-to-paid funnel |
| F-007 | Topic predictions: career, relationships, family, education, money themes, wellbeing themes | Answer common life interests | P0 for one launch topic; others P1 as rule packs pass | Premium categories |
| F-008 | Ask Astro chat | Ask personal questions naturally | P0 | AI credits/subscription |
| F-009 | Conversation history, then follow-up context | Maintain continuity | P0 history; P1 follow-ups | Retention |
| F-010 | Astrology Details | Optional method/evidence transparency | P0 | Trust |
| F-011 | Save/share prediction privately | Revisit useful insights | P0 | Retention |
| F-012 | Basic personal chart summary | Connect profile to personal insights | P0 | Activation |
| F-013 | One premium report | Deeper structured value | P0 | One-time/subscription |
| F-014 | Subscription, entitlement and usage centre | Understand and manage premium | P0 | Monetisation |
| F-015 | Weekly/monthly outlook | Longer planning horizon | P1 | Premium |
| F-016 | Life timeline | Explore upcoming periods | P1 | Premium |
| F-017 | Compatibility | Explore relationship themes | P1 | Premium/report |
| F-018 | Annual and expanded life reports | Comprehensive personal content | P1 | Report purchase |
| F-019 | Hindi/Telugu complete journeys | Regional accessibility | P1 | Growth |
| F-020 | Personalised opt-in notifications | Timely return without spam | P1 | Retention |
| F-021 | Mobile apps | Native mobile engagement | P1 | Distribution |
| F-022 | Family profiles | Manage profiles with appropriate consent | P2 | Premium |
| F-023 | Voice-based Ask Astro | Conversational accessibility | P2 | Premium |
| F-024 | Best Time Finder / Muhurta | Practical timing utility | P2 | Premium |
| F-025 | Advanced chart explorer | Optional technical exploration | P2 | Engagement |
| F-026 | Shareable report links with revocation | Share selected content safely | P1 | Acquisition |
| F-027 | Referral experiments | Invite family/friends | P2 | Acquisition |
| F-028 | SEO public content pages | Search discovery | P1 | Acquisition |
| F-029 | Consolidated prediction | One answer from Parāśari, KP and Praśna, showing where they agree and differ | P0 | Signature feature |

## 3. P0 feature requirements

### Onboarding and profile
- Explain the service as traditional interpretive guidance.
- Ask only for information required for the selected experience.
- Capture birth date, local time, precision/uncertainty, place and timezone.
- Unknown time remains unknown; show which experiences may be limited.
- Confirm the resolved location and time details before calculation.
- Allow users to edit birth details and understand that changed inputs may change results.

### Home, and My Day when released
- Personalised greeting; daily overview when released.
- Selected life-area summaries.
- Clear time window and balanced language.
- Prominent Ask Astro entry point.
- Resume recent prediction or conversation.
- Notification prompts only after value is demonstrated and consent is obtained.

### Topic predictions
- Start with one launch topic, then add topics whose rule packs have passed source review, expert review and tests.
- Each prediction contains summary, time window, supporting themes, reflective guidance, limitations and Astrology Details.
- Do not show a topic as supported until its evidence pack is approved.

### Ask Astro
- Natural-language questions and suggested prompts.
- Answer-first format with optional follow-up.
- Classify the question; decline topics without approved rule packs.
- Confirm the question time and place, then run Parāśari, KP and Praśna and return one consolidated answer.
- If a system cannot run, still answer from the others and show how many were used.
- Persist question, workflow, evidence IDs, model/prompt version and answer.
- Abstain or ask for missing information when evidence is inadequate.
- Give feedback controls (helpful/not helpful) and report an issue.

### Astrology Details
- Show the method used and why it was selected.
- Show relevant chart factors and time periods.
- Show approved rule/source references and calculation settings.
- Explain terms in plain language.
- Show each system's conclusion separately under the consolidated answer; never imply agreement is a certainty score.

### Reports and commerce
- Preview report contents and price before purchase.
- Generate asynchronously and notify user when ready.
- Provide accessible web and PDF versions.
- Enforce entitlements server-side.
- Show credits/allowance and renewal date.
- Preserve user data and export access after cancellation.

## 4. Prediction content taxonomy

Initial topic taxonomy:
1. Daily overall outlook.
2. Career and work.
3. Love and relationships.
4. Marriage and partnership.
5. Education and learning.
6. Family and home.
7. Money and financial themes (never investment recommendations).
8. Wellbeing themes (never diagnosis or treatment).
9. Personal growth.

Each content pack must define supported input requirements, applicable system/evaluator, rule IDs, time-window semantics, uncertainty language, exclusions, locale review and golden cases.

## 5. Cross-cutting requirements

- **Personalisation:** account context is permission-scoped; no cross-user leakage.
- **Explainability:** prediction summary and Astrology Details are generated from the same stored evaluation.
- **Reproducibility:** input, settings, engine and knowledge release are immutable references.
- **Localisation:** canonical concepts and human-reviewed translations.
- **Accessibility:** semantic controls, keyboard navigation, contrast and screen-reader support.
- **Privacy:** user controls for birth profiles, conversations, reports and share links.
- **Safety:** no deterministic life outcome, fear-based content, medical/legal/financial advice or guaranteed claims.
- **Reliability:** graceful handling of unknown birth time, unavailable calculations, AI provider failures and payment delays.

## 6. Explicit non-features for launch

- Astrologer discovery, booking, consultations or live chat/video.
- Professional client CRM, team accounts and practitioner analytics.
- Social feed, public prediction wall or community forums.
- Remedy/gemstone marketplace.
- User-selectable system complexity as a mandatory onboarding step.
- AI-generated chart calculations or unsupported rules.
- A numeric or opaque score combining Parāśari, KP and Praśna. The consolidated prediction uses labelled agreement instead.
