# Astro Consumer UX and Information Architecture

Status: Consumer-first B2C baseline

## Experience principles
Premium but accessible, calm, clear and multilingual. Lead with the user's life topic or question, not astrology terminology. The default experience is prediction-first; technical detail is optional and discoverable. Avoid fear-based or deterministic language. Separate astronomical facts, traditional interpretations and AI explanations.

## Consumer primary navigation
**Home · Predictions · Ask Astro · Compatibility · Profile**

Use a five-destination mobile bottom navigation. Technical charting is not a primary destination; it is reached through Astrology Details on a result or through a secondary Charts area in Profile.

## Consumer onboarding
1. Welcome and concise traditional-practice disclaimer.
2. Select language.
3. Sign up/sign in with low friction.
4. Create a birth profile: date, time, time precision, place and timezone.
5. Support unknown/approximate time and explain its impact.
6. Confirm birth details.
7. Generate first useful personalised insight.
8. Offer (do not force) an introduction to Astrology Details.

## Home
- Personalised greeting; daily outlook when released.
- At-a-glance career, relationships, money, family and wellbeing themes.
- Today's guidance and relevant upcoming period.
- Prominent Ask Astro entry point.
- Continue reading/saved insight.
- User-controlled notifications and clear preference controls.

## Predictions
- Daily, weekly, monthly and annual views.
- Topic hubs: career, love/relationships, marriage, money, family, education, personal growth and wellbeing.
- Life timeline with date ranges and clear uncertainty.
- Plain-language summary first, then practical reflective guidance.
- Optional Astrology Details on every supported prediction.
- Never imply guaranteed events or scientifically validated forecasting.

## Ask Astro
- Chat-style natural-language interface.
- Suggested questions for first-time users.
- Follow-up questions with clear context.
- Answer first; supporting explanation second.
- "Astrology Details" affordance for methodology and evidence.
- Confirm question time and place before answering.
- Show one consolidated answer with its agreement label, for example "Systems agree (3 of 3)".
- Clear abstention and safe redirection when evidence/method is inadequate.
- Conversation history, delete controls and feedback.

## Compatibility
- Add/select two profiles with consent safeguards.
- Relationship overview, strengths and areas for understanding.
- Optional traditional matching details under Astrology Details.
- Avoid deterministic relationship outcomes, coercive recommendations or unsupported claims.
- Shareable report requires explicit user action and revocation controls.

## Reports
- Personal life overview.
- Career and education.
- Relationship and compatibility.
- Annual outlook.
- Preview before purchase; clear price and contents.
- PDF/web report with accessible design, privacy controls and revocable share link.

## Astrology Details (optional technical tab/panel)
- Show what Parāśari, KP and Praśna each concluded, and why any of them could not answer.
- Relevant chart factors, placements, periods, houses, cusps/significators where applicable.
- Supporting rule references and source citations.
- Calculation settings, birth-time precision, evaluator version and knowledge release.
- Plain-language glossary for technical terms.
- Do not name the systems used, their rules or their sources to users. State it plainly when the signs disagree.
- Do not expose unsupported internal confidence as certainty.

## Profile and settings
- Personal and family birth profiles.
- Saved predictions, chats and reports.
- Optional chart explorer.
- Language and terminology preferences.
- Notifications, privacy, data export/deletion and consent.
- Subscription, credits, payment history and help.

## Secondary chart experience
- North and South Indian chart layouts; East Indian may follow.
- Responsive chart with accessible textual equivalent.
- Tap/click placements to open explanations.
- Distinguish signs, houses, planets, nakṣatra and cusp layers.
- Provide table view alternative and validated SVG/PNG/PDF export.
- Keep advanced chart terminology out of default consumer surfaces.

## Multilingual experience
Initial UI locales English, Hindi and Telugu; Sanskrit terminology layer. Store canonical concept IDs separately from translations. Allow IAST, Devanagari and supported local-script display within Astrology Details. Use ICU plural/date/number formatting. Calculations always use explicit instants and timezones, independent of locale. Human review required for astrology translations.

## Design system
Consumer-first, editorial and reassuring. Clear hierarchy, readable cards, warm but restrained celestial accents, strong typography and accessible contrast. Avoid neon gradients, glowing zodiac wheels, alarmist warning colors and cluttered technical dashboards. Web WCAG 2.2 AA; mobile dynamic type and screen-reader labels.

### In the web app
- Colours and type are in `apps/web/tailwind.config.ts` and `globals.css`: pale sky background, white cards, dark ink, and marigold for the sun and the current choice. Teal, marigold and brick mark favourable, mixed and take care, always with words. The typeface is Anek, which also has Devanagari and Telugu versions for later.
- Shared pieces are in `src/components/ui.tsx`. Use them for new pages. The menu and footer are in the root layout, so they stay still between pages.
- The birth dial (`moment-dial.tsx`) shows only the date and time entered. The sky ring (`sky-ring.tsx`) shows only positions the engine calculated.
- Motion shows what changed: one main movement at a time, mostly under half a second. All of it stops when the person's device asks for reduced motion.

## Language and safety
Prefer "traditional interpretation", "may indicate", "this period may be useful for". Avoid guaranteed/certain, diagnosis, cure, assured investment or legal outcome. Every prediction/report carries a concise disclaimer. Do not use anxiety, fear or urgency to drive engagement or purchases.
