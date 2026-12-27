import type { BirthDetails, Precision } from "./types";

/** Null means the fact depends on a birth time that is missing or not exact enough. */
type Maybe<T> = T | null;
export type Row = Record<string, unknown>;
export type DashaPeriod = { level?: string; planet: string; start: Maybe<string>; end: Maybe<string> };
export type ListedPeriod = { planet?: string; sign?: string; yogini?: string; years?: number; start: string; end: string; sub_periods?: ListedPeriod[] };
export type Dasha = { available: boolean; possible_first_lords?: string[]; recommended_for_chart?: Maybe<boolean>; periods?: Maybe<ListedPeriod[]> };
export type VargaChart = {
  chart: string; name: string; association: string;
  ascendant: { sign: Maybe<string>; degree: Maybe<number> };
  planets: { name: string; sign: Maybe<string>; degree: Maybe<number>; house: Maybe<number> }[];
};
export type VedicPlanet = {
  name: string; sanskrit: string; sign: Maybe<string>; sign_lord: Maybe<string>; longitude: Maybe<number>;
  degree: Maybe<number>; minute: Maybe<number>; second: Maybe<number>;
  nakshatra: Maybe<string>; nakshatra_pada: Maybe<number>; nakshatra_lord: Maybe<string>; house: Maybe<number>;
  speed: Maybe<number>; latitude: Maybe<number>; retrograde: Maybe<boolean>; motion: Maybe<string>;
  combust: Maybe<boolean>; dignity: Maybe<string>; vargottama: Maybe<boolean>; pushkara_navamsa: Maybe<boolean>; sandhi: Maybe<boolean>;
  aspected_houses: Maybe<number[]>; aspected_planets: Maybe<string[]>;
};
type Lords = { sign_lord: Maybe<string>; star_lord: Maybe<string>; sub_lord: Maybe<string>; sub_sub_lord: Maybe<string> };
export type VedicResult = {
  versions: { engine: string; ephemeris: string; timezone_data: string; knowledge_release: { id: string; version: string } };
  settings: Record<string, string | number>;
  birth: { date: string; time: Maybe<string>; utc: Maybe<string>; utc_offset_minutes: Maybe<number>; daylight_saving: Maybe<boolean>; timezone: string; latitude: number; longitude: number; place: { label: string; verified: boolean; timezone_verified: boolean } };
  reliability: { birth_time: Precision; status: string; warnings: { code: string; text: string }[]; depends_on_birth_time: Record<string, unknown[]>; changes_if_time_is_off_by: Record<string, string[]> };
  identity: Record<string, Maybe<string | number>>;
  panchanga: Record<string, Maybe<string | number>> & { lunar_month: Record<string, Maybe<string | number | boolean>> };
  planets: VedicPlanet[];
  conditions: { conjunctions: Maybe<string[][]>; mutual_aspects: Maybe<string[][]>; planetary_wars: Maybe<unknown[]> };
  ascendant: { sign: Maybe<string>; longitude: Maybe<number>; degree: Maybe<number>; minute: Maybe<number>; second: Maybe<number>; nakshatra: Maybe<string>; nakshatra_pada: Maybe<number> };
  houses: { house: number; name: string; significations: string; sign: Maybe<string>; lord: Maybe<string>; lord_in_house: Maybe<number>; planets: Maybe<string[]>; aspecting_planets: Maybe<string[]> }[];
  bhava_chalit: { house: number; start: Maybe<number>; middle: Maybe<number>; end: Maybe<number>; planets: Maybe<string[]> }[];
  divisional_charts: VargaChart[];
  shadbala: { planet: string; sthana: Maybe<number>; dig: Maybe<number>; kala: Maybe<number>; cheshta: Maybe<number>; naisargika: Maybe<number>; drik: Maybe<number>; rupas: Maybe<number>; required_rupas: number }[];
  other_strengths: { planet: string; ishta_phala: Maybe<number>; kashta_phala: Maybe<number>; vimshopaka: Record<string, Maybe<number>>; avasthas: Record<string, Maybe<string | string[]>> }[];
  ashtakavarga: { signs: string[]; bhinnashtakavarga: Record<string, Maybe<number[]>>; prastarashtakavarga?: Record<string, Record<string, Maybe<number[]>>>; sarvashtakavarga: Maybe<number[]> };
  advanced: Row & { chara_karakas: { karaka: string; planet: Maybe<string> }[]; sthira_karakas?: { karaka: string; planet: string }[]; arudhas: { house: number; sign: Maybe<string> }[] };
  dashas: { vimshottari: Dasha & { first_lord?: string; balance?: Maybe<{ years: number; months: number; days: number }>; date_uncertainty_days?: number }; ashtottari: Dasha; chara: Dasha; yogini?: Dasha };
  yogas: { status: string; findings: Maybe<{ id: string; name: string; kind: string; status: string; rule: string; exceptions: string; exceptions_met: Maybe<string[]>; source: string; evidence: Maybe<Row[]> }[]> };
  compatibility: Record<string, Maybe<string | number>>;
  traditional: { status: string; findings: Maybe<Row & { unfavourable?: Maybe<Record<string, string>> }> };
  output_hash: string;
  // Added in engine 0.2, so profiles saved before that do not have them.
  bhava_bala?: { house: number; lord: Maybe<number>; direction: Maybe<number>; aspect: Maybe<number>; occupants: Maybe<number>; rising: Maybe<number>; rupas: Maybe<number> }[];
  friendships?: { planet: string; other: string; natural: string; temporary: Maybe<string>; combined: Maybe<string> }[];
  outer_planets?: { name: string; sign: Maybe<string>; degree: Maybe<number>; nakshatra: Maybe<string>; nakshatra_pada: Maybe<number>; house: Maybe<number>; retrograde: Maybe<boolean> }[];
  western_aspects?: Record<"planets" | "houses", Maybe<{ from: string; to: string | number; aspect: string; from_exact: number; strength: number }[]>>;
  astronomy?: Record<string, Maybe<string | number>>;
  saturn_periods?: { available: boolean; until: string; periods: Maybe<{ kind: string; phase: Maybe<string>; saturn_sign: string; start: string; end: Maybe<string> }[]> };
  kp?: { available: boolean; settings?: Record<string, string | number>; cusps?: ({ house: number; longitude: number } & Lords)[]; planets?: ({ name: string; house: Maybe<number>; signifies_by_star: Maybe<number[]>; signifies_by_sub: Maybe<number[]> } & Lords)[]; vimshottari?: Dasha };
  lal_kitab?: { status: string; findings: Maybe<{ houses: { name: string; house: Maybe<number> }[]; periods: ListedPeriod[] }> };
};
export type VedicProfile = { id: string; person_id: string; created_at: string; /** Without the name, which can change while the profile does not. */ birth: Omit<BirthDetails, "display_name">; result: VedicResult; current_periods: DashaPeriod[] };

type Placed = { name: string; sign: string; degree: number; nakshatra: string; nakshatra_pada: number; retrograde: boolean; house: Maybe<number> };
export type Transits = { at: string; planets: (Placed & { house_from_moon: Maybe<number>; points_of_8: Maybe<number> })[] };
export type YearChart = {
  year: number; completed_age: number; start: string; end: string; ascendant: { sign: string; degree: number };
  planets: Placed[]; muntha: { sign: string; house: number }; mudda_dasha: ListedPeriod[];
};
