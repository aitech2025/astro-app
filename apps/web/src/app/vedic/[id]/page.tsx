import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Problem } from "@/components/notices";
import { Note, PageTitle } from "@/components/ui";
import { ViewNav } from "@/components/vedic/view-nav";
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
      <Link href="/profile" className="link inline-block py-2">Birth profiles</Link>
      <PageTitle title={`Vedic profile${name ? ` for ${name}` : ""}`}>Born {birthText(birth)}.</PageTitle>
      {!result.saturn_periods && (
        <Note className="mb-4">This is an older version. Open the profile again from <Link className="link" href="/profile">Birth profiles</Link> to see everything Astro now calculates.</Note>
      )}
      {result.reliability.warnings.map((w) => <Note key={w.code} className="mb-4">{w.text}</Note>)}
      <ViewNav base={`/vedic/${id}`} views={VIEWS} current={view} />
      <div key={view} className="enter pt-6 [&>:first-child]:mt-0">{body}</div>
      <p className="mt-6 text-ink-soft">Positions are calculated. What they are said to mean is traditional belief, not proven fact.</p>
    </AppShell>
  );
}
