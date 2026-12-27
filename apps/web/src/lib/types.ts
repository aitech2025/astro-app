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

export type Finding = {
  rule_id: string; text: string; status: "applied" | "cancelled" | "uncertain" | "needs_birth_time";
  direction: "favourable" | "cautionary" | "mixed" | "descriptive"; strength: string | null; planet: string | null;
  source: { locator: string };
};
export type Period = { start: string; end: string; date_uncertainty_days: number; main_planet?: string; sub_planet?: string };
export type SystemName = "parashari" | "kp" | "prashna";
export type SystemAnswer = {
  system: SystemName; conclusion: "supportive" | "mixed" | "cautionary" | "abstained";
  abstention_reason: string | null; findings: Finding[]; timing: Period[];
};
export type Prediction = {
  topic: string; outcome: Outcome; agreement_label: string; systems_answered: number;
  shared_timing: Period[]; systems: SystemAnswer[];
};
export type ChartPlanet = {
  name: string; longitude: number | null; possible_signs: string[]; house: number | null;
  nakshatra: string | null; pada: number | null; retrograde: boolean | null;
};
export type Movement = {
  planet: string; sign: string; house: number | null; points_of_8: number | null;
  direction: "favourable" | "cautionary" | "balanced" | null;
};
export type KpChart = {
  cusps: { house: number; longitude: number; sign_lord: string | null; star_lord: string | null; sub_lord: string | null }[];
};
type SystemDetails<Chart> = {
  settings: Record<string, string | number>; rule_pack_status: string | null; chart: Chart | null;
  current_period: Period | null; movements: Movement[];
};
export type Reading = {
  id: string; person_id: string; created_at: string; birth: BirthDetails;
  result: {
    as_of: string; birth_time_known: boolean; themes: Finding[]; predictions: Prediction[];
    systems: {
      parashari: SystemDetails<{ rising_sign: string | null; planets: ChartPlanet[] }> & { chart: { rising_sign: string | null; planets: ChartPlanet[] } };
      kp: SystemDetails<KpChart>;
      prashna: SystemDetails<null>;
    };
  };
};
