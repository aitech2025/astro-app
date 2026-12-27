import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Problem } from "@/components/notices";
import { read } from "@/lib/api";
import type { BirthProfile } from "@/lib/types";
import type { Transits, VedicProfile, YearChart } from "@/lib/vedic";
import { birthText } from "@/lib/words";
import { Advanced, Calculation, Dashas, Identity, Kundli, Planets, ThisYear } from "./views";

const VIEWS = [
  ["identity", "Identity"], ["kundli", "Charts"], ["dasha", "Life periods"], ["year", "This year"],
  ["planets", "Planets"], ["advanced", "Advanced"], ["calculation", "Calculation"],
] as const;

/** The yearly chart running now: this year's, or last year's if this year's birthday is still to come. */
async function runningYear(id: string): Promise<YearChart | null> {
  const now = new Date();
  for (const year of [now.getUTCFullYear(), now.getUTCFullYear() - 1]) {
    const reply = await read<YearChart>(`vedic-profiles/${id}/years/${year}`);
    if (reply.status !== "ok") return null;
    if (new Date(reply.data.start) <= now) return reply.data;
  }
  return null;
}

export default async function VedicProfilePage({ params, searchParams }: { params: Promise<{ id: string }>; searchParams: Promise<{ view?: string }> }) {
  const id = encodeURIComponent((await params).id);
  const wanted = (await searchParams).view;
  const view = VIEWS.find(([key]) => key === wanted)?.[0] ?? "identity";
  const [reply, people] = await Promise.all([read<VedicProfile>(`vedic-profiles/${id}`), read<BirthProfile[]>("birth-profiles")]);
  if (reply.status !== "ok") return <Problem title="Vedic profile" status={reply.status} />;
  const profile = reply.data;
  const { birth, result } = profile;
  const name = people.status === "ok" ? people.data.find((p) => p.person_id === profile.person_id)?.display_name : undefined;
  let body;
  if (view === "year") {
    const [transits, year] = await Promise.all([read<Transits>(`vedic-profiles/${id}/transits`), runningYear(id)]);
    body = <ThisYear profile={profile} transits={transits.status === "ok" ? transits.data : null} year={year} />;
  } else {
    const View = { identity: Identity, kundli: Kundli, dasha: Dashas, planets: Planets, advanced: Advanced, calculation: Calculation }[view];
    body = <View profile={profile} />;
  }
  return (
    <AppShell>
      <article className="max-w-5xl">
        <Link href="/profile" className="text-sm text-slate-600 underline">Birth profiles</Link>
        <h1 className="mt-3 break-words text-3xl font-semibold">Vedic profile{name && ` for ${name}`}</h1>
        <p className="mt-2 text-sm leading-6 text-slate-600">Born {birthText(birth)}.</p>
        {!result.saturn_periods && (
          <p className="mt-4 rounded-xl bg-amber-50 p-4 text-sm leading-6 text-amber-950">This is an older version. Open the profile again from <Link className="underline" href="/profile">Birth profiles</Link> to see everything Astro now calculates.</p>
        )}
        {result.reliability.warnings.map((w) => <p key={w.code} className="mt-4 rounded-xl bg-amber-50 p-4 text-sm leading-6 text-amber-950">{w.text}</p>)}
        <nav aria-label="Vedic profile" className="mt-6 flex flex-wrap gap-2">
          {VIEWS.map(([key, label]) => (
            <Link key={key} href={`/vedic/${id}?view=${key}`} aria-current={view === key ? "page" : undefined}
              className={`rounded-full border px-4 py-2 text-sm font-medium ${view === key ? "border-midnight bg-midnight text-white" : "border-slate-300 bg-white text-slate-700"}`}>{label}</Link>
          ))}
        </nav>
        {body}
        <p className="mt-6 text-xs leading-5 text-slate-500">Positions are calculated. What they are said to mean is traditional belief, not proven fact.</p>
      </article>
    </AppShell>
  );
}
