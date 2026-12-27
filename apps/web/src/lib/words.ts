import type { BirthDetails, Outcome } from "./types";

export const OUTCOME: Record<Exclude<Outcome, null>, string> = { supportive: "Mostly favourable", mixed: "Mixed", cautionary: "Take care" };
export const outcomeText = (outcome: Outcome) => (outcome ? OUTCOME[outcome] : "No overall reading");
export const outcomeTone = (outcome: Outcome | "abstained") => (({ supportive: "good", mixed: "mixed", cautionary: "care", abstained: "plain" }) as const)[outcome ?? "abstained"];
export const topicText = (topic: string) => (topic === "career" ? "Career" : "Money");

export const dateText = (iso: string) =>
  new Date(iso).toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

export function birthText(birth: BirthDetails): string {
  const time = birth.local_birth_time?.slice(0, 5);
  const when = !time ? "time not known"
    : birth.time_precision === "approximate" ? `around ${time}, give or take ${birth.time_uncertainty_minutes} minutes`
    : birth.time_precision === "rounded" ? `about ${time}` : `at ${time}`;
  return `${dateText(birth.birth_date)}, ${when}, ${birth.place.label}`;
}

/** The latest date of birth of someone who is 18 today. */
export function latestBirthDate(): string {
  const now = new Date();
  return new Date(Date.UTC(now.getUTCFullYear() - 18, now.getUTCMonth(), now.getUTCDate())).toISOString().slice(0, 10);
}
