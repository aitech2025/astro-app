# Vedic profile: what it calculates and how

The profile turns a name, date, time and place of birth into one saved record. Later features should read it instead of recalculating. It covers the owner's "Complete Vedic User Profile" specification except where noted at the end.

**Status:** draft. No astrologer has approved the conventions or the yoga rules (M3.10).

Code: `services/api/app/domains/profile`. Try it without saving anything:

```bash
python -m app.cli --name Asha --date 1990-01-01 --time 12:00 --place "Hyderabad, Telangana" --vedic-profile
```

## How it works

1. The local birth time becomes UTC, using the pinned timezone data.
2. If the time is uncertain, every few minutes of the possible range is a separate candidate. An unknown time means the whole day.
3. Everything is calculated for each candidate, from full-precision longitudes.
4. Facts that agree everywhere are kept. The rest are left empty, and `reliability` lists the possible values. Degrees and dates are given only when a time was stated.
5. The result is rounded to nine decimals, hashed and saved with its settings and versions.

No AI, clock or network takes part, so the same input always gives the same profile. For an exact time, `reliability.changes_if_time_is_off_by` says what 1, 5 or 15 minutes would change.

## Saving

Each saved profile is one row in `vedic_profiles` that the database refuses to change. Asking again returns the same row unless the birth details, a setting, the engine, the planet data, the timezone data or the draft-rule switch changed. Then the whole profile is recalculated and the old one is kept. The name is not stored in it. The periods running now, today's planet positions and the yearly chart are worked out on request.

## Conventions

"BPHS" is Brihat Parashara Hora Shastra; "BJ" is Brihat Jataka. Verse numbers follow one English edition and need checking against the edition the reviewer uses.

| Topic | Choice | Source or reason |
|---|---|---|
| Zodiac, nodes, houses | Lahiri, mean nodes, whole sign | Same as the prediction engine |
| Bhava chalit | Sripati: ascendant and midheaven are midpoints. Shown beside the main houses, never mixed with them | Common practice |
| Sunrise | Upper edge of the Sun, standard refraction, sea level | Almanac standard; some panchangas use the centre |
| Weekday | Changes at sunrise | Traditional |
| Tithi, yoga, karana | At the birth moment, not at sunrise | Birth charts need the moment |
| Lunar month | Named from the Sun's sign at the new moon; extra when the sign does not change. Amanta and Purnimanta both given | Standard rule. A lost (kshaya) month is not marked |
| Years | Shaka; Vikrama from Chaitra; southern 60-year cycle | Other regions start the year differently |
| Ayana and season | By the sidereal Sun; by lunar month | Some use the tropical Sun |
| Nakshatra tables | Deities and elements from Brihat Samhita 98 and 32; symbols, gana, yoni and nadi from general practice | |
| Varna | By Moon sign, as in matching | The older star-based grouping ranks people by caste and is left out |
| Aspects | By whole sign: all the seventh; Mars 4 and 8, Jupiter 5 and 9, Saturn 3 and 10; nodes the seventh only | BPHS 26 |
| Dignity | Moolatrikona by degree, then exaltation, debility, own sign, then compound friendship | BPHS 3. The prediction engine uses whole signs from BJ, so the two can differ |
| Rahu and Ketu | Dignity and combustion left empty | Traditions differ |
| Stationary, sandhi | Slower than a tenth of mean motion; within 1° of a sign edge | Engineering choice |
| Divisional charts | Parashara's scheme for all sixteen | BPHS 6 |
| Vimshottari | 365.25-day year | Same as the prediction engine |
| Shadbala | Six parts. The Sun's ayana is doubled, then counted once more as motion, as the Moon's paksha is. Drekkana strength goes to male, female, then neuter planets | BPHS 27. Some authors swap the last two |
| Aspect strength in Shadbala | A quarter of the net aspect | BPHS also adds all of Jupiter's and Mercury's aspect; left out, as most software does |
| Ishta and Kashta | Average of exaltation and motion; the rest of 60 | BPHS 28. Sripati uses a square root |
| Ashtakavarga | Tables from BJ 9 | Same as the prediction engine. BPHS differs in four places, for the Moon and Venus |
| House strength (Bhava Bala) | Lord's Shadbala, direction, a quarter of the net aspect plus all of Jupiter's and Mercury's, planets in the house, and rising sign. Measured at Sripati house middles | BPHS 27.26-31. Twilight births are not separated |
| Sade Sati, Small Panoti | Saturn in signs 12, 1 and 2, and 4 and 8, from the Moon sign, with every retrograde return | General practice. Listed to the end of 2052, where DE421 stops |
| Yogini Dasha | 24 periods from the birth star; each is divided in proportion to the 36-year round | BPHS 46.195-199 |
| Chara sub-periods | Twelve equal parts, from the next sign and ending with the period's own | General practice. BPHS starts from the sign itself or its seventh |
| Yearly chart | Cast for the birthplace when the Sun returns to its sidereal birth longitude; muntha and Mudda Dasha | General practice. Exact birth times only |
| Planet states | By degree and by sign; also by thirds of a sign, and the nine conditions, all that apply | BPHS 45. Thirds are general practice |
| Vashya, paya, ghatak | Tables in general use. Paya shows both answers where lists disagree; the ghatak yoga is left out for the same reason. Paya and ghatak are drafts | No cleared source |
| KP section | KP's own ayanamsha, Placidus cusps and Vimshottari dates | Saved for the prediction engine and never mixed with the rest. Not sent to the app, because users are not shown the methods |
| Candidates | Exact positions at every possible birth moment | The prediction engine's input, not sent to the app. The finely divided charts are left out beyond 60 minutes of uncertainty, where they never settle |
| Outer planets, Western aspects | Shown separately; no rule uses them | Printed reports include them |
| Lal Kitab | Houses and the 35-year round only; a draft | General practice |
| Jaimini | Seven karakas; the seven classical lords for arudhas. Kept in their own section | BPHS 29 and 32 |
| Ashtottari | With Abhijit; says whether the text recommends it for the chart | BPHS 46.17-22. Programs divide Saturn's period around Abhijit differently, by up to 10 months |
| Chara Dasha | At most 12 years a sign. Scorpio and Aquarius count to the stronger of their two lords' signs, or take the longer count if equal | BPHS 46. Methods vary widely |

## Yogas and doshas

Each finding gives its rule, exceptions, source, whether that source was read, and the placements behind it. Rules marked "general practice" still need a cleared source. Status is `present`, `cancelled`, `absent`, `depends_on_birth_time` or `needs_partner`. Nadi, Bhakoot and Gana doshas compare two people, so one profile cannot show them.

Yogas, doshas and lucky attributes appear only when `ASTRO_ALLOW_DRAFT_RULES` is on. Otherwise they read `awaiting_approval`, including in profiles saved earlier.

## Checks against other software

| Checked | Against | Result |
|---|---|---|
| Positions, speed, latitude, ascendant, midheaven; 60 invented births | Swiss Ephemeris | Planets within 3 arcseconds, angles within 17, sunrise and sunset within 26 seconds |
| Fifteen divisional charts, same births | PyJHora | 6,278 of 6,300 planet signs agree, and 899 of 900 ascendants. The rest look like edge cases: the two programs place planets a few arcseconds apart |
| Tithi, pada, lunar month | PyJHora | Agree, except one birth two hours after a new moon, where it uses the month at sunrise |
| Vimshottari and Ashtottari | PyJHora | Same lord every time. Dates within 4 days, except Ashtottari births under Saturn |
| Arudhas | PyJHora | Agree, except Scorpio and Aquarius, where it uses two lords |
| Shadbala | PyJHora | Natural, exaltation, angular-house, year, month and weekday parts agree. Directional and aspect parts agree in most cases. Totals differ, because the programs define the other parts differently |
| One full chart, item by item | A commercial astrology report | All but 5 of 160 divisional placements, all ashtakavarga points, chalit, karakas and all twelve Chara Dasha periods agree. So do its Yogini main periods, Chara sub-periods and KP lords. Sade Sati dates agree within a day. The yearly chart starts six minutes apart, with the same signs, because of its Sun position. The 5 come from its planet positions, up to 109 arcseconds from Swiss Ephemeris, and its D7 boundaries. One of them, a Moon in D45, is within an arcsecond of the line |

That report's Shadbala differs in four choices: 22.5, 15, 7.5, 3.75 and 1.875 points for friendships with 45 for any own sign in the birth chart (ours follow BPHS), Mercury as a benefic beside the Sun, declination without latitude, and 300 rather than 390 as the Sun's minimum. The reviewer should confirm ours.

Its house strength leaves out the planets in each house and the rising sign, which BPHS includes.

D2, karakas and Chara Dasha periods were checked on that one chart only. Six of these births are in `tests/fixtures/profile_reference.json`. A reviewer should check Shadbala against a worked example in print. Neither program is part of the app.

## Not included

- **Narayana Dasha:** needs a cleared source.
- **Gemstones:** withheld until reviewed separately.
- **Birth district:** the place data has town, state and country only.
- **Birth time source:** the birth form does not ask for it.
- **Phone, photo, gender and name script:** account fields, not calculations.
- **Predictions and remedies printed in commercial reports,** including Lal Kitab's: no cleared source, and many concern health, death or children.
- **Lists of lucky and unlucky numbers or metals beyond the draft table:** no rule could be traced.

## Pages

`/vedic/{id}` has seven views: identity, charts, life periods, this year, planets, advanced and calculation. Charts are drawn in the browser as North or South Indian diagrams, with a text description for screen readers. Without a settled rising sign, a chart shows signs only and names the planets it cannot place. The first sign is never guessed. Code: `apps/web/src/app/vedic`, `apps/web/src/components/vedic` and `apps/web/src/lib/kundli.ts`.
