# Astro Consolidated Prediction Policy

**Status:** Direction set by the product owner on 2026-12-27; the rules below are a draft for domain review
**Policy version:** 0.1 for combining conclusions; section 7 was replaced on 2026-12-27 at the owner's request

## 1. Decision

Astro evaluates a question with three systems, Parāśari, KP and Praśna, and gives the consumer one consolidated prediction.

Each system still reaches its own conclusion using only its own rules. Astro combines the three *conclusions*, never the rules. The consumer sees one answer. Which systems were used is not shown (section 7).

This replaces the earlier position that cross-system corroboration stays disabled.

## 2. What each system needs

| System | Works from | Without a birth time |
|---|---|---|
| Parāśari | Birth date, time and place | Limited to factors that do not need the Lagna, or abstains |
| KP (birth chart) | Birth date, time and place | Abstains: cusps need a birth time |
| Praśna | The moment and place the question is asked | Not affected |

Praśna needs a question. A page that nobody asked a question on, such as a daily outlook, cannot include it. So:

- **Question-led predictions** use all three systems. This is the launch experience: the consumer picks or types a question, and confirms the question time and place.
- **Predictions without a question** (daily, weekly, monthly) use Parāśari and KP, and say that two systems were used.

KP also has its own horary method. It is out of scope for the first release, so that one question-time chart is not counted twice.

## 3. Calculation settings

The systems share astronomical positions but not settings. Each has its own approved calculation profile, including ayanāṃśa and house or cusp convention. One consolidated prediction can therefore refer to up to three calculations.

## 4. Conclusion from each system

For the same topic and period, each evaluator returns one of:

- **Supportive**
- **Mixed**
- **Cautionary**
- **Abstained**, with a reason: missing input, no approved rule, or insufficient evidence

It also returns its time windows, evidence and limitations. The way a system turns its rules into one of these conclusions belongs to that system's rule pack and needs domain approval.

## 5. How conclusions are combined

Abstained systems are left out of the comparison but always listed. Apply the first row that matches:

| # | Conclusions from the systems that answered | Agreement label | Consolidated outcome |
|---|---|---|---|
| 1 | None answered | No prediction | Explain why and what is missing |
| 2 | Only one answered | One system only | That system's conclusion |
| 3 | At least one supportive and at least one cautionary | Systems differ | Mixed; show both sides |
| 4 | All the same | Systems agree | The shared conclusion |
| 5 | Mixed, plus supportive or cautionary | Partly agree | The supportive or cautionary conclusion if more systems hold it than hold mixed; otherwise mixed |

Examples:

| Parāśari | KP | Praśna | Label | Outcome |
|---|---|---|---|---|
| Supportive | Supportive | Supportive | Systems agree | Supportive |
| Supportive | Supportive | Mixed | Partly agree | Supportive |
| Supportive | Mixed | Mixed | Partly agree | Mixed |
| Supportive | Supportive | Cautionary | Systems differ | Mixed, both sides shown |
| Abstained | Abstained | Supportive | One system only | Supportive |

### Timing
- Compare time windows only between systems that support the consolidated outcome.
- If their windows overlap, show the overlap as the shared period.
- If they do not overlap, show each window. Never average dates.

## 6. Rules that must hold

1. No system reads another system's rules, evidence or conclusion.
2. Consolidation is deterministic code with a version number. AI does not decide the outcome or the label.
3. Every statement in the consolidated prediction links to the system and evidence behind it.
4. Disagreement is always shown, never hidden or outvoted silently.
5. The number of matching rules is not a weight. No system outranks another unless a reviewed later version says so.
6. **Agreement is not a probability or proof.** Parāśari and KP use the same birth data and the same Vimśottarī sequence, so their agreement is not independent confirmation. Do not show a percentage, star rating or "accuracy" figure.
7. Changing this policy creates a new version. Past predictions keep the version they were made with.

## 7. What the consumer sees

1. The answer in plain language.
2. The time window.
3. Whether the signs agree, partly agree or pull in different directions, in words that name no system and give no count.
4. Points in favour and points for care.
5. Limits, such as an approximate birth time.

The consumer does not see the names of the systems, their rules, sources or tables. The owner decided this on 2026-12-27. Each system's conclusion, factors, settings, sources and reason for abstaining stay in the stored reading, for review and support.

## 8. Acceptance tests

- Every combination of the four conclusions across three systems (64 cases) returns the expected label and outcome.
- The order in which systems finish does not change the result.
- One system failing or abstaining does not block the others.
- A system's result is identical whether it runs alone or with the others.
- An explanation that hides a disagreement or adds a probability is rejected.

## 9. Launch gate

The public launch needs an approved rule pack for all three systems on the launch topic. Internal and closed-beta builds may run with fewer systems if the reading says it rests on fewer signs.

| System | Source position on 2026-12-27 | Needed before launch |
|---|---|---|
| Parāśari | Brihat Jataka (Aiyar, 1905) is recorded as public domain. Its career chapter relies on Navāṃśa (D9). No mention of Vimśottarī was found in that text. | D9 in the first release, and a cleared source for Vimśottarī timing |
| KP | *Astrology for Beginners* (K. Subramaniam) appears to be in copyright. The owner confirmed access to use it on 2026-12-27. Draft rules use its method in our own words | A KP reviewer's approval, and legal review of the rights for commercial use |
| Praśna | No cleared Praśna text in the repository | A cleared edition or licensed translation, and the choice of tradition |

## 10. Decisions still open

1. The named domain reviewer for each system.
2. The Praśna tradition to follow.
3. How to treat the same question asked again. Proposed: reuse the first question chart unless the circumstances have changed.
4. Whether any system should lead for particular question types. Proposed: no, until reviewers approve it.
