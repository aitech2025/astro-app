export type Place = { label: string; latitude: number; longitude: number; iana_timezone: string };
export type Precision = "exact" | "rounded" | "approximate" | "unknown";
export type Relationship = "self" | "family" | "friend" | "other";

export type BirthDetails = {
  display_name: string;
  birth_date: string;
  local_birth_time: string | null;
  time_precision: Precision;
  time_uncertainty_minutes: number | null;
  dst_fold: number | null;
  place: Place;
};
export type BirthProfile = BirthDetails & { id: string; person_id: string; relationship: Relationship | null };

export type Outcome = "supportive" | "mixed" | "cautionary" | null;
export type ReadingSummary = {
  id: string; person_id: string; display_name: string; created_at: string;
  outcomes: { topic: string; outcome: Outcome }[];
};

export type Period = { start: string; end: string; date_uncertainty_days: number };
export type PointKind = "favourable" | "cautionary" | "mixed";
/** One area of life. It never says which methods were used; the API keeps that to itself. */
export type Area = {
  topic: string; title: string; outcome: Outcome; answer: string; agreement: string | null;
  points: { kind: PointKind; text: string; faint: boolean }[]; themes: string[];
  periods: (Period & { now: boolean })[]; needs_better_time: boolean;
};
export type ChartPlanet = {
  name: string; longitude: number | null; possible_signs: string[]; house: number | null;
  nakshatra: string | null; pada: number | null; retrograde: boolean | null;
};
export type Movement = { planet: string; sign: string; house: number | null; direction: "favourable" | "cautionary" | "balanced" | null };
export type Reading = {
  id: string; person_id: string; created_at: string; birth: BirthDetails;
  result: {
    as_of: string; birth_time_known: boolean; draft: boolean; predictions_available: boolean;
    summary: string[]; areas: Area[]; character: string[];
    chart: { rising_sign: string | null; planets: ChartPlanet[] };
    current_period: (Period & { main_planet: string; sub_planet: string }) | null;
    movements: Movement[];
  };
};
