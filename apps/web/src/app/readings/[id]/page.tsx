import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Problem } from "@/components/notices";
import { SkyRing } from "@/components/sky-ring";
import { Tabs } from "@/components/tabs";
import { Card, DataTable, Disclosure, Fact, Facts, Note, PageTitle, Pill, Section, type Tone } from "@/components/ui";
import { read } from "@/lib/api";
import type { Finding, Period, Prediction, Reading, SystemAnswer, SystemName } from "@/lib/types";
import { OUTCOME, birthText, dateText, outcomeText, outcomeTone, topicText } from "@/lib/words";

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
const POINTS: Record<Finding["direction"], Tone> = { favourable: "good", cautionary: "care", mixed: "mixed", descriptive: "plain" };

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
      <Link href="/predictions" className="link inline-block py-2">All readings</Link>
      <PageTitle title={`Reading for ${birth.display_name}`}>Born {birthText(birth)}. Prepared on {dateText(created_at)}.</PageTitle>
      <Note>
        {noRules ? "This shows the birth chart. Predictions are off until an astrologer has approved the rules."
          : parashari.rule_pack_status === "draft" ? "Draft. An astrologer has not reviewed these rules yet. This is traditional interpretation, not a proven forecast."
          : "This is traditional interpretation, not a proven forecast."}
      </Note>
      <Card className="mt-6 grid gap-8 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)] lg:items-center lg:gap-12">
        <SkyRing planets={planets} rising={parashari.chart.rising_sign} movements={parashari.movements} today={dateText(result.as_of)} />
        <div>
          <h2 className="heading text-2xl">The sky at birth</h2>
          <p className="mb-5 mt-2 text-ink-soft">Choose a planet to see where it was. {parashari.movements.length > 0 && "Switch the date to see where it had moved by the day of this reading."}</p>
          <Facts className="">
            <Fact term="Rising sign">{parashari.chart.rising_sign ?? "Needs a birth time"}</Fact>
            <Fact term="Moon sign">{moon.possible_signs.join(" or ")}</Fact>
            <Fact term="Current life period">{now ? `${now.main_planet}, with sub-period ${now.sub_planet} until ${dateText(now.end)}` : "Needs a more exact birth time"}</Fact>
          </Facts>
        </div>
      </Card>
      {!noRules && result.predictions.map((p) => <PredictionCard key={p.topic} prediction={p} today={result.as_of} />)}
      {result.themes.length > 0 && (
        <Section title="Character"><ul className="grid gap-x-10 md:grid-cols-2">{result.themes.map((f) => <li key={f.rule_id} className="border-t border-line py-3 text-lg leading-7">{f.text}</li>)}</ul></Section>
      )}
      {parashari.movements.length > 0 && (
        <Disclosure title={`Planet movements on ${dateText(result.as_of)}`}>
          <p className="mb-2 text-ink-soft">Background only. This does not change the readings above.</p>
          <DataTable caption="Planet movements" head={["Planet", "Now in", "Effect"]} rows={parashari.movements.map((m) => [m.planet, m.sign, m.direction ? MOVEMENT[m.direction] : "Needs a birth time"])} />
        </Disclosure>
      )}
      <Disclosure title="Astrology details">
        <h3 className="heading text-lg">Planet positions</h3>
        <DataTable caption="Planet positions" head={["Planet", "Sign", "Degrees", "House", "Star"]} rows={planets.map((p) => [
          p.name + (p.retrograde && !["Rahu", "Ketu"].includes(p.name) ? " (retrograde)" : ""), p.possible_signs.join(" or "),
          p.longitude === null ? "–" : `${(p.longitude % 30).toFixed(2)}°`, p.house ?? "–", p.nakshatra ? `${p.nakshatra} ${p.pada}` : "–"])} />
        {kp.chart && (
          <><h3 className="heading mt-8 text-lg">KP house cusps</h3>
            <DataTable caption="KP house cusps" head={["House", "Degrees", "Sign lord", "Star lord", "Sub lord"]} rows={kp.chart.cusps.map((c) => [
              c.house, `${c.longitude.toFixed(2)}°`, c.sign_lord ?? "Varies", c.star_lord ?? "Varies", c.sub_lord ?? "Varies"])} /></>
        )}
      </Disclosure>
    </AppShell>
  );
}

function PredictionCard({ prediction, today }: { prediction: Prediction; today: string }) {
  const { topic, outcome, systems, shared_timing } = prediction;
  return (
    <Section title={topicText(topic)} aside={<Pill tone={outcomeTone(outcome)}>{outcomeText(outcome)}</Pill>}>
      <p className="mb-5 text-ink-soft">{prediction.agreement_label} ({prediction.systems_answered} of 3 answered).</p>
      {shared_timing.length > 0 && <div className="mb-7"><Periods title="Periods the agreeing systems share" periods={shared_timing} today={today} /></div>}
      <Tabs label={`${topicText(topic)}: what each tradition says`} items={systems.map((s) => ({
        id: s.system, label: SYSTEM[s.system], hint: s.conclusion === "abstained" ? "No answer" : OUTCOME[s.conclusion], content: <Answer answer={s} today={today} />,
      }))} />
    </Section>
  );
}

function Answer({ answer, today }: { answer: SystemAnswer; today: string }) {
  const findings = applied(answer.findings);
  return (
    <>
      {answer.abstention_reason && <p className="mb-4 text-ink-soft">{REASON[answer.abstention_reason]}</p>}
      <ul>
        {findings.map((f) => (
          <li key={f.rule_id} className="grid gap-x-5 gap-y-1.5 border-t border-line py-3.5 sm:grid-cols-[7.5rem_1fr]">
            <span><Pill tone={POINTS[f.direction]}>{DIRECTION[f.direction]}</Pill></span>
            <span className="text-lg leading-7">{f.text} <span className="block text-base leading-6 text-ink-soft">{f.source.locator}</span></span>
          </li>
        ))}
      </ul>
      {answer.timing.length > 0 && <div className="mt-6"><Periods title="Periods linked to this" periods={answer.timing} today={today} /></div>}
    </>
  );
}

/** Each period as a bar on one shared line of time, with the day of the reading marked. */
function Periods({ title, periods, today }: { title: string; periods: Period[]; today: string }) {
  const times = [...periods.flatMap((p) => [p.start, p.end]), today].map((d) => new Date(d).getTime());
  const from = Math.min(...times), length = Math.max(...times) - from || 1;
  const place = (iso: string) => (new Date(iso).getTime() - from) / length * 100;
  return (
    <div>
      <h3 className="heading text-lg">{title}</h3>
      <ul className="mt-2 space-y-3">
        {periods.map((p) => (
          <li key={p.start}>
            <span className="tabular-nums">{span(p)}</span>
            <span aria-hidden className="relative mt-1 block h-3 rounded-full bg-canvas">
              <span className="grow-x absolute inset-y-0 rounded-full bg-gold" style={{ left: `${place(p.start)}%`, width: `max(${place(p.end) - place(p.start)}%, .75rem)` }} />
              <span className="absolute -inset-y-1 w-[3px] -translate-x-1/2 rounded-full bg-ink" style={{ left: `${place(today)}%` }} />
            </span>
          </li>
        ))}
      </ul>
      <p className="mt-2 text-base text-ink-soft">The dark line is {dateText(today)}, the day of this reading.</p>
    </div>
  );
}
