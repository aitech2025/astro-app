import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Problem, primary } from "@/components/notices";
import { read } from "@/lib/api";
import type { ReadingSummary } from "@/lib/types";
import { dateText, outcomeText } from "@/lib/words";

export default async function Predictions() {
  const readings = await read<ReadingSummary[]>("readings");
  if (readings.status !== "ok") return <Problem title="Predictions" status={readings.status} />;
  return (
    <AppShell>
      <h1 className="text-3xl font-semibold">Saved readings</h1>
      {readings.data.length === 0 && (
        <><p className="mt-4 text-sm text-slate-600">Your readings will be kept here.</p>
          <Link href="/profile" className={`${primary} mt-6`}>Go to birth profiles</Link></>
      )}
      <ul className="mt-6 max-w-3xl space-y-3">
        {readings.data.map((r) => (
          <li key={r.id}>
            <Link href={`/readings/${r.id}`} className="block rounded-2xl border bg-white p-5 hover:border-amber-600">
              <span className="flex flex-wrap items-baseline justify-between gap-2"><span className="break-words font-semibold">{r.display_name}</span>
                <span className="text-xs text-slate-500">{dateText(r.created_at)}</span></span>
              <span className="mt-2 block text-sm first-letter:uppercase text-slate-600">{r.outcomes.map((o) => `${o.topic}: ${outcomeText(o.outcome).toLowerCase()}`).join(" · ")}</span>
            </Link>
          </li>
        ))}
      </ul>
    </AppShell>
  );
}
