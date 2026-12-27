import type { BirthDetails, Outcome } from "./types";

const OUTCOME: Record<Exclude<Outcome, null>, string> = { supportive: "Mostly favourable", mixed: "Mixed", cautionary: "Take care" };
export const outcomeText = (outcome: Outcome) => (outcome ? OUTCOME[outcome] : "No overall reading");
export const outcomeTone = (outcome: Outcome | "abstained") => (({ supportive: "good", mixed: "mixed", cautionary: "care", abstained: "plain" }) as const)[outcome ?? "abstained"];
const TOPIC: Record<string, string> = { career: "Career", money: "Money", home: "Home life", learning: "Learning", others: "Getting on with others" };
export const topicText = (topic: string) => TOPIC[topic] ?? topic;

// Spelled out here because browsers and the server can shorten month names differently.
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const dated = (iso: string, letters?: number) => {
  const d = new Date(iso);
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()].slice(0, letters)} ${d.getUTCFullYear()}`;
};
export const dateText = (iso: string) => dated(iso);

export function birthText(birth: Omit<BirthDetails, "display_name">): string {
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

const shortDate = (iso: string) => dated(iso, 3);
export const spanText = (p: { start: string | null; end: string | null }) =>
  p.start && p.end ? `${shortDate(p.start)} to ${shortDate(p.end)}` : p.start ? `from ${shortDate(p.start)}` : "Dates need a birth time";
