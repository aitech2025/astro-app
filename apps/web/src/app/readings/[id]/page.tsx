import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Problem } from "@/components/notices";
import { SkyRing } from "@/components/sky-ring";
import { Card, DataTable, Disclosure, Fact, Facts, Note, PageTitle, Pill, Section, type Tone } from "@/components/ui";
import { read } from "@/lib/api";
import type { Area, Period, PointKind, Reading } from "@/lib/types";
import { birthText, dateText, outcomeText, outcomeTone } from "@/lib/words";

const POINTS: Record<PointKind, { label: string; tone: Tone }> = {
  favourable: { label: "In favour", tone: "good" }, cautionary: { label: "Take care", tone: "care" }, mixed: { label: "Both ways", tone: "mixed" },
};
const MOVEMENT = { favourable: "Helpful", cautionary: "Testing", balanced: "Even" };
const span = (p: Period) => `${dateText(p.start)} to ${dateText(p.end)}${p.date_uncertainty_days ? `, give or take ${p.date_uncertainty_days} days` : ""}`;

export default async function ReadingPage({ params }: { params: Promise<{ id: string }> }) {
  const reply = await read<Reading>(`readings/${encodeURIComponent((await params).id)}`);
  if (reply.status !== "ok") return <Problem title="Reading" status={reply.status} />;
  const { birth, result, created_at } = reply.data;
  const { planets, rising_sign } = result.chart;
  const moon = planets.find((p) => p.name === "Moon")!;
  const now = result.current_period;
  const answered = result.areas.filter((a) => a.outcome);
  const open = result.areas.filter((a) => !a.outcome);
  return (
    <AppShell>
      <Link href="/predictions" className="link inline-block py-2">All readings</Link>
      <PageTitle title={`Reading for ${birth.display_name}`}>Born {birthText(birth)}. Prepared on {dateText(created_at)}.</PageTitle>
      <Note>
        {!result.predictions_available ? "This shows the birth chart. Predictions are off until an astrologer has approved the rules."
          : result.draft ? "Draft. An astrologer has not reviewed the rules yet. This is traditional interpretation, not a proven forecast."
          : "This is traditional interpretation, not a proven forecast."}
      </Note>
      {result.summary.length > 0 && (
        <section className="on-dark mt-6 rounded-card bg-ink p-5 text-white sm:p-9">
          <h2 className="heading text-2xl text-gold">In short</h2>
          <ul className="mt-4 max-w-3xl space-y-3 text-lg leading-7">{result.summary.map((line) => <li key={line}><SummaryLine text={line} /></li>)}</ul>
        </section>
      )}
      {answered.map((a) => <AreaCard key={a.topic} area={a} today={result.as_of} />)}
      {open.length > 0 && (
        <Section title="Not answered">
          <ul>{open.map((a) => (
            <li key={a.topic} className="grid gap-x-6 gap-y-1 border-t border-line py-3.5 sm:grid-cols-[14rem_1fr]">
              <span className="heading text-lg">{a.title}</span>
              <span><span className="text-ink-soft">{a.answer}</span>{a.themes.map((t) => <span key={t} className="mt-1 block">{t}</span>)}</span>
            </li>))}</ul>
        </Section>
      )}
      {result.character.length > 0 && (
        <Section title="Character"><ul className="grid gap-x-10 md:grid-cols-2">{result.character.map((text) => <li key={text} className="border-t border-line py-3 text-lg leading-7">{text}</li>)}</ul></Section>
      )}
      <Card className="mt-6 grid gap-8 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)] lg:items-center lg:gap-12">
        <SkyRing planets={planets} rising={rising_sign} movements={result.movements} today={dateText(result.as_of)} />
        <div>
          <h2 className="heading text-2xl">The sky at birth</h2>
          <p className="mb-5 mt-2 text-ink-soft">Choose a planet to see where it was. {result.movements.length > 0 && "Switch the date to see where it had moved by the day of this reading."}</p>
          <Facts className="">
            <Fact term="Rising sign">{rising_sign ?? "Needs a birth time"}</Fact>
            <Fact term="Moon sign">{moon.possible_signs.join(" or ")}</Fact>
            <Fact term="Current life period">{now ? `${now.main_planet}, with sub-period ${now.sub_planet} until ${dateText(now.end)}` : "Needs a more exact birth time"}</Fact>
          </Facts>
        </div>
      </Card>
      {result.movements.length > 0 && (
        <Disclosure title={`Planet movements on ${dateText(result.as_of)}`}>
          <p className="mb-2 text-ink-soft">Background only. This does not change the predictions above.</p>
          <DataTable caption="Planet movements" head={["Planet", "Now in", "Effect"]} rows={result.movements.map((m) => [m.planet, m.sign, m.direction ? MOVEMENT[m.direction] : "Needs a birth time"])} />
        </Disclosure>
      )}
      <Disclosure title="Planet positions">
        <DataTable caption="Planet positions" head={["Planet", "Sign", "Degrees", "House", "Star"]} rows={planets.map((p) => [
          p.name + (p.retrograde && !["Rahu", "Ketu"].includes(p.name) ? " (retrograde)" : ""), p.possible_signs.join(" or "),
          p.longitude === null ? "–" : `${(p.longitude % 30).toFixed(2)}°`, p.house ?? "–", p.nakshatra ? `${p.nakshatra} ${p.pada}` : "–"])} />
      </Disclosure>
    </AppShell>
  );
}

/** Lines such as "Take care: ..." start with a label, which is made to stand out. */
function SummaryLine({ text }: { text: string }) {
  const cut = text.indexOf(": ");
  return cut < 0 ? text : <><strong className="text-gold">{text.slice(0, cut + 1)}</strong>{text.slice(cut + 1)}</>;
}

function AreaCard({ area, today }: { area: Area; today: string }) {
  return (
    <Section title={area.title} aside={<Pill tone={outcomeTone(area.outcome)}>{outcomeText(area.outcome)}</Pill>}>
      <p className="mb-5 text-ink-soft">{area.answer} {area.agreement} {area.needs_better_time && "A more exact time of birth could add to this."}</p>
      <ul>
        {area.points.map((p) => (
          <li key={p.kind + p.text} className="grid gap-x-5 gap-y-1.5 border-t border-line py-3.5 sm:grid-cols-[7.5rem_1fr]">
            <span><Pill tone={POINTS[p.kind].tone}>{POINTS[p.kind].label}</Pill></span>
            <span className="text-lg leading-7">{p.text}{p.faint && <span className="text-base text-ink-soft"> A faint sign.</span>}</span>
          </li>
        ))}
      </ul>
      {area.themes.length > 0 && (
        <div className="mt-5"><h3 className="heading text-lg">Also linked with this</h3>
          <ul className="mt-2 list-disc space-y-1 pl-5">{area.themes.map((t) => <li key={t}>{t}</li>)}</ul></div>
      )}
      {area.periods.length > 0 && <div className="mt-6"><Periods periods={area.periods} today={today} /></div>}
    </Section>
  );
}

/** Each period as a bar on one shared line of time, with the day of the reading marked. */
function Periods({ periods, today }: { periods: Period[]; today: string }) {
  const times = [...periods.flatMap((p) => [p.start, p.end]), today].map((d) => new Date(d).getTime());
  const from = Math.min(...times), length = Math.max(...times) - from || 1;
  const place = (iso: string) => (new Date(iso).getTime() - from) / length * 100;
  return (
    <div>
      <h3 className="heading text-lg">Periods linked to this</h3>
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
