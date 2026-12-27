import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Problem } from "@/components/notices";
import { Card, PageTitle, Pill, primary } from "@/components/ui";
import { read } from "@/lib/api";
import type { ReadingSummary } from "@/lib/types";
import { dateText, outcomeText, outcomeTone, topicText } from "@/lib/words";

export default async function Predictions() {
  const readings = await read<ReadingSummary[]>("readings");
  if (readings.status !== "ok") return <Problem title="Predictions" status={readings.status} />;
  return (
    <AppShell>
      <PageTitle title="Saved readings">{readings.data.length > 0 && "Each one stays as it was on the day you made it."}</PageTitle>
      {readings.data.length === 0 && (
        <Card className="max-w-xl"><p>Your readings will be kept here. Add someone&apos;s birth details to make the first one.</p>
          <Link href="/profile" className={`${primary} mt-6`}>Go to birth profiles</Link></Card>
      )}
      <ul className="stagger space-y-3">
        {readings.data.map((r, i) => (
          <li key={r.id} style={{ "--i": i } as React.CSSProperties}>
            <Link href={`/readings/${r.id}`} className="group grid items-center gap-x-6 gap-y-4 rounded-card bg-white p-5 transition-shadow duration-300 hover:shadow-[inset_0_0_0_2px_#f7ab0a] lg:grid-cols-[minmax(12rem,1fr)_auto_auto] sm:px-7">
              <span className="min-w-0"><span className="heading block break-words text-xl">{r.display_name}</span><span className="text-ink-soft">{dateText(r.created_at)}</span></span>
              <span className="flex max-w-2xl flex-wrap gap-x-5 gap-y-2">{r.outcomes.filter((o) => o.outcome).map((o) => (
                <span key={o.topic} className="flex items-center gap-2"><span className="text-ink-soft">{topicText(o.topic)}</span><Pill tone={outcomeTone(o.outcome)}>{outcomeText(o.outcome)}</Pill></span>
              ))}{r.outcomes.every((o) => !o.outcome) && <Pill>No overall reading</Pill>}</span>
              <ArrowRight size={22} aria-hidden className="hidden transition-transform duration-300 ease-settle group-hover:translate-x-1 lg:block" />
            </Link>
          </li>
        ))}
      </ul>
    </AppShell>
  );
}
