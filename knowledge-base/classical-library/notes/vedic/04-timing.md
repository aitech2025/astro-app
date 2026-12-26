# Timing: dashas, transits and ashtakavarga

## Vimshottari dasha (the standard today)
A 120-year cycle started by the Moon's nakshatra at birth. The source is the Parashari tradition, **not** Brihat Jataka. Table: [Wikipedia, Dasha](https://en.wikipedia.org/wiki/Dasha_(astrology)).

| Lord | Years | Nakshatras |
|---|---|---|
| Ketu | 7 | Ashwini, Magha, Mula |
| Venus | 20 | Bharani, Purva Phalguni, Purva Ashadha |
| Sun | 6 | Krittika, Uttara Phalguni, Uttara Ashadha |
| Moon | 10 | Rohini, Hasta, Shravana |
| Mars | 7 | Mrigashira, Chitra, Dhanishtha |
| Rahu | 18 | Ardra, Swati, Shatabhisha |
| Jupiter | 16 | Punarvasu, Vishakha, Purva Bhadrapada |
| Saturn | 19 | Pushya, Anuradha, Uttara Bhadrapada |
| Mercury | 17 | Ashlesha, Jyeshtha, Revati |

**Formulas**
- Balance at birth = lord's years × (part of the nakshatra still to cross ÷ 13°20').
- Sub-period = main years × sub-lord's years ÷ 120, starting with the main lord.

**Example.** Moon at 5° sidereal Aries is in Ashwini, lord Ketu. 8°20' of 13°20' remains, which is 0.625. Balance = 7 × 0.625 = 4.375 years, then Venus for 20 years. The Venus-Sun sub-period lasts 20 × 6 ÷ 120 = 1 year.

## Varahamihira's older system
[BJ 8](../../texts/vedic/brihat-jataka/ch08-planetary-periods-dasas-and-antardasas.md) gives different dashas. The strongest of the lagna, Sun and Moon goes first, then planets in kendras from it, then the next houses. [BJ 8.1](../../texts/vedic/brihat-jataka/ch08-planetary-periods-dasas-and-antardasas.md). He also lists natural life periods: Moon 1 year, Mars 2, Mercury 9, Venus 20, Jupiter 18, Sun 20, Saturn 50. [BJ 8.9](../../texts/vedic/brihat-jataka/ch08-planetary-periods-dasas-and-antardasas.md)

A period is good when its lord sits in the lagna or in the 3rd, 6th, 10th or 11th. [BJ 8.10](../../texts/vedic/brihat-jataka/ch08-planetary-periods-dasas-and-antardasas.md). If you build software, keep the two systems separate.

## Transits (gochara)
Counted from the birth Moon. Favourable places, from [BS 104.4](../../texts/vedic/brihat-samhita/ch104-effects-of-planetary-motions.md):

| Planet | Good places from the Moon |
|---|---|
| Sun | 3, 6, 10, 11 |
| Moon | 1, 3, 6, 7, 10, 11 |
| Mars, Saturn | 3, 6, 11 |
| Mercury | 2, 4, 6, 8, 10, 11 |
| Jupiter | 2, 5, 7, 9, 11 |
| Venus | all except 6, 7, 10 |

When results arrive within a sign: Sun and Mars at the start, Jupiter and Venus in the middle, Saturn and Moon near the end, Mercury throughout. [BJ 22.6](../../texts/vedic/brihat-jataka/ch22-miscellaneous-yogas.md)

**Sade Sati** is Saturn's passage through the 12th, 1st and 2nd from the Moon, about 7½ years. *(general)*. The table above agrees that these are not good places for Saturn.

## Ashtakavarga
A scoring system that refines transits. For each planet, certain houses counted from eight points (seven planets and the lagna) score one point. A sign with more points gives better transits. [BJ 9.1-7](../../texts/vedic/brihat-jataka/ch09-ashtakavarga.md), [BJ 9.8](../../texts/vedic/brihat-jataka/ch09-ashtakavarga.md)

Totals: Sun 48, Moon 49, Mars 39, Mercury 54, Jupiter 56, Venus 52, Saturn 39, together **337**. I transcribed all 56 lists from the text into [reference-tables.json](../../data/reference-tables.json), and they add up to these standard totals.
