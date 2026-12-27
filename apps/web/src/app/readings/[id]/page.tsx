import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Problem } from "@/components/notices";
import { read } from "@/lib/api";
import type { Finding, Period, Prediction, Reading, SystemAnswer, SystemName } from "@/lib/types";
import { OUTCOME, birthText, dateText, outcomeText } from "@/lib/words";

const SYSTEM: Record<SystemName, string> = { parashari: "Parāśari", kp: "KP", prashna: "Praśna" };
const REASON: Record<string, string> = {
  birth_time_needed: "The answer depends on the time of birth, which is not known.",
  birth_time_too_uncertain: "The answer changes within the range given for the time of birth.",
  insufficient_evidence: "The rules that matched describe themes but point in no direction.",
  no_approved_rules: "An astrologer has not approved the rules yet.",
  no_question: "This system answers a question asked at a set moment. It is not built yet.",
};
const DIRECTION: Record<Finding["direction"], string> = { favourable: "In favour", cautionary: "Take care", mixed: "Both ways", descriptive: "Theme" };
const MOVEMENT = { favourable: "Helpful", cautionary: "Testing", balanced: "Even" };
const TONE: Record<string, string> = { supportive: "bg-emerald-100 text-emerald-900", mixed: "bg-amber-100 text-amber-950", cautionary: "bg-orange-100 text-orange-950" };
const cell = "border-t px-3 py-2 text-left";

const ORDER: Finding["direction"][] = ["favourable", "cautionary", "mixed", "descriptive"];

/** What applies, pointers first. Two rules can lead to the same theme, which is shown once. */
function applied(findings: Finding[]): Finding[] {
  const found = findings.filter((f) => f.status === "applied").sort((a, b) => ORDER.indexOf(a.direction) - ORDER.indexOf(b.direction));
  return found.filter((f, i) => f.direction !== "descriptive" || found.findIndex((g) => g.text === f.text) === i);
}
const span = (p: Period) => `${dateText(p.start)} to ${dateText(p.end)}${p.date_uncertainty_days ? `, give or take ${p.date_uncertainty_days} days` : ""}`;

export default async function ReadingPage({ params }: { params: Promise<{ id: string }> }) {
  const reply = await read<Reading>(`readings/${encodeURIComponent((await params).id)}`);
  if (reply.status !== "ok") return <Problem title="Reading" status={reply.status} />;
  const { birth, result, created_at } = reply.data;
  const { parashari, kp } = result.systems;
  const planets = parashari.chart.planets;
  const moon = planets.find((p) => p.name === "Moon")!;
  const now = parashari.current_period;
  const noRules = result.predictions.every((p) => p.systems.slice(0, 2).every((s) => s.abstention_reason === "no_approved_rules" || s.abstention_reason === "birth_time_needed") && !p.systems[0].findings.length);
  return (
    <AppShell>
      <article className="max-w-3xl">
        <Link href="/predictions" className="text-sm text-slate-600 underline">All readings</Link>
        <h1 className="mt-3 break-words text-3xl font-semibold">Reading for {birth.display_name}</h1>
        <p className="mt-2 text-sm leading-6 text-slate-600">Born {birthText(birth)}. Prepared on {dateText(created_at)}.</p>
        <p className="mt-5 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm leading-6 text-amber-950">
          {noRules ? "This shows the birth chart. Predictions are off until an astrologer has approved the rules."
            : parashari.rule_pack_status === "draft" ? "Draft. An astrologer has not reviewed these rules yet. This is traditional interpretation, not a proven forecast."
            : "This is traditional interpretation, not a proven forecast."}
        </p>
        <dl className="mt-6 grid gap-3 sm:grid-cols-3">
          <Fact term="Rising sign">{parashari.chart.rising_sign ?? "Needs a birth time"}</Fact>
          <Fact term="Moon sign">{moon.possible_signs.join(" or ")}</Fact>
          <Fact term="Current life period">{now ? `${now.main_planet}, with sub-period ${now.sub_planet} until ${dateText(now.end)}` : "Needs a more exact birth time"}</Fact>
        </dl>
        {!noRules && result.predictions.map((p) => <PredictionCard key={p.topic} prediction={p} />)}
        {result.themes.length > 0 && (
          <Section title="Character"><ul className="list-disc space-y-2 pl-5 text-sm leading-6">{result.themes.map((f) => <li key={f.rule_id}>{f.text}</li>)}</ul></Section>
        )}
        {parashari.movements.length > 0 && (
          <Section title={`Planet movements on ${dateText(result.as_of)}`}>
            <p className="mb-3 text-sm text-slate-600">Background only. This does not change the readings above.</p>
            <Table head={["Planet", "Now in", "Effect"]} rows={parashari.movements.map((m) => [m.planet, m.sign, m.direction ? MOVEMENT[m.direction] : "Needs a birth time"])} />
          </Section>
        )}
        <details className="mt-6 rounded-2xl border bg-white p-6">
          <summary className="cursor-pointer font-semibold">Astrology details</summary>
          <h3 className="mt-5 text-sm font-semibold">Planet positions</h3>
          <Table head={["Planet", "Sign", "Degrees", "House", "Star"]} rows={planets.map((p) => [
            p.name + (p.retrograde && !["Rahu", "Ketu"].includes(p.name) ? " (retrograde)" : ""), p.possible_signs.join(" or "),
            p.longitude === null ? "–" : `${(p.longitude % 30).toFixed(2)}°`, p.house ?? "–", p.nakshatra ? `${p.nakshatra} ${p.pada}` : "–"])} />
          {kp.chart && (
            <><h3 className="mt-6 text-sm font-semibold">KP house cusps</h3>
              <Table head={["House", "Degrees", "Sign lord", "Star lord", "Sub lord"]} rows={kp.chart.cusps.map((c) => [
                c.house, `${c.longitude.toFixed(2)}°`, c.sign_lord ?? "Varies", c.star_lord ?? "Varies", c.sub_lord ?? "Varies"])} /></>
          )}
        </details>
      </article>
    </AppShell>
  );
}

function PredictionCard({ prediction }: { prediction: Prediction }) {
  const { topic, outcome, systems, shared_timing } = prediction;
  return (
    <Section title={topic === "career" ? "Career" : "Money"} aside={<span className={`rounded-full px-3 py-1 text-sm font-medium ${outcome ? TONE[outcome] : "bg-slate-100 text-slate-700"}`}>{outcomeText(outcome)}</span>}>
      <p className="text-sm text-slate-600">{prediction.agreement_label} ({prediction.systems_answered} of 3 answered).</p>
      {shared_timing.length > 0 && <Periods title="Periods the agreeing systems share" periods={shared_timing} />}
      {systems.map((s) => <Answer key={s.system} answer={s} />)}
    </Section>
  );
}

function Answer({ answer }: { answer: SystemAnswer }) {
  const findings = applied(answer.findings);
  return (
    <div className="mt-5 border-t pt-4">
      <h3 className="text-sm font-semibold">{SYSTEM[answer.system]}: {answer.conclusion === "abstained" ? "No answer" : OUTCOME[answer.conclusion]}</h3>
      {answer.abstention_reason && <p className="mt-1 text-sm text-slate-600">{REASON[answer.abstention_reason]}</p>}
      <ul className="mt-2 space-y-2 text-sm leading-6">
        {findings.map((f) => (
          <li key={f.rule_id}><span className="font-medium">{DIRECTION[f.direction]}:</span> {f.text}{" "}
            <span className="text-xs text-slate-500">({f.source.locator})</span></li>
        ))}
      </ul>
      {answer.timing.length > 0 && <Periods title="Periods linked to this" periods={answer.timing} />}
    </div>
  );
}

function Periods({ title, periods }: { title: string; periods: Period[] }) {
  return <div className="mt-3 text-sm"><p className="font-medium">{title}</p><ul className="mt-1 list-disc pl-5 leading-6">{periods.map((p) => <li key={p.start}>{span(p)}</li>)}</ul></div>;
}

function Fact({ term, children }: { term: string; children: React.ReactNode }) {
  return <div className="rounded-2xl border bg-white p-4"><dt className="text-xs text-slate-500">{term}</dt><dd className="mt-1 text-sm font-medium">{children}</dd></div>;
}

function Section({ title, aside, children }: { title: string; aside?: React.ReactNode; children: React.ReactNode }) {
  return <section className="mt-6 rounded-2xl border bg-white p-6"><div className="mb-3 flex flex-wrap items-center justify-between gap-3"><h2 className="text-xl font-semibold">{title}</h2>{aside}</div>{children}</section>;
}

function Table({ head, rows }: { head: string[]; rows: (string | number)[][] }) {
  return (
    <div className="mt-2 overflow-x-auto"><table className="w-full text-sm">
      <thead><tr>{head.map((h) => <th key={h} scope="col" className="px-3 py-2 text-left text-xs font-medium text-slate-500">{h}</th>)}</tr></thead>
      <tbody>{rows.map((row) => <tr key={row[0]}>{row.map((value, i) => <td key={i} className={cell}>{value}</td>)}</tr>)}</tbody>
    </table></div>
  );
}
