export const SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"];

export type Placement = { name: string; sign: string | null; retrograde?: boolean | null };
/** What a drawing needs: the sign and planets of each house, from the first. */
export type Kundli = {
  title: string; note?: string;
  /** Sign of the first house. Null when the birth time does not settle it: then only signs can be drawn. */
  first: string | null;
  planets: Placement[];
  /** Houses that do not follow the signs, such as Chalit. Drawn only in the northern style. */
  houses?: { sign: string; planets: string[] }[];
};

const SHORT: Record<string, string> = { Sun: "Su", Moon: "Mo", Mars: "Ma", Mercury: "Me", Jupiter: "Ju", Venus: "Ve", Saturn: "Sa", Rahu: "Ra", Ketu: "Ke", Uranus: "Ur", Neptune: "Ne", Pluto: "Pl" };
export type Mark = { text: string; retrograde: boolean };
/** Rahu and Ketu always move backwards, so marking them would say nothing. */
export const mark = (p: Placement): Mark => ({ text: SHORT[p.name] ?? p.name, retrograde: !!p.retrograde && p.name !== "Rahu" && p.name !== "Ketu" });

export function byHouse(k: Kundli): { sign: number; planets: Placement[] }[] | null {
  if (k.houses) {
    return k.houses.map((h) => ({ sign: SIGNS.indexOf(h.sign), planets: h.planets.map((name) => k.planets.find((p) => p.name === name) ?? { name, sign: h.sign }) }));
  }
  if (!k.first) return null;
  const start = SIGNS.indexOf(k.first);
  return SIGNS.map((_, n) => ({ sign: (start + n) % 12, planets: k.planets.filter((p) => p.sign === SIGNS[(start + n) % 12]) }));
}

export const bySign = (k: Kundli) => SIGNS.map((sign) => k.planets.filter((p) => p.sign === sign));
export const unplaced = (k: Kundli) => k.houses ? [] : k.planets.filter((p) => p.sign === null).map((p) => p.name);

/** The drawing in words, for people who cannot see it. */
export function inWords(k: Kundli): string {
  const houses = byHouse(k);
  const names = (list: Placement[]) => list.map((p) => p.name).join(", ");
  const parts = houses
    ? houses.map((h, i) => ({ at: `house ${i + 1} (${SIGNS[h.sign]})`, planets: h.planets }))
    : bySign(k).map((planets, i) => ({ at: SIGNS[i], planets }));
  return `${k.title}. ${k.first ? `First house ${k.first}. ` : ""}${parts.filter((p) => p.planets.length).map((p) => `${names(p.planets)} in ${p.at}`).join("; ")}.`;
}
