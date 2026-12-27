import type { ReactNode } from "react";
import { ChevronDown } from "lucide-react";

export { Section } from "@/components/ui";

/** The pieces that long result pages are made of. */
export function Fact({ term, children }: { term: string; children: ReactNode }) {
  return <div className="rounded-card bg-white p-5"><dt className="text-base text-ink-soft">{term}</dt><dd className="heading mt-1 text-xl">{children}</dd></div>;
}

/** The first column names the row. Wide tables scroll inside their own box. */
export function Table({ label, head, rows }: { label: string; head: string[]; rows: ReactNode[][] }) {
  return (
    <div className="mt-2 overflow-x-auto" role="region" aria-label={label} tabIndex={0}><table className="w-full text-base tabular-nums">
      <thead><tr>{head.map((h, i) => <th key={i} scope="col" className="py-2 pr-5 text-left align-bottom font-medium text-ink-soft">{h}</th>)}</tr></thead>
      <tbody>{rows.map((row, r) => (
        <tr key={r} className="border-t border-line transition-colors hover:bg-canvas/60">{row.map((value, i) => i === 0
          ? <th key={i} scope="row" className="whitespace-nowrap py-2.5 pr-5 text-left align-top font-semibold">{value}</th>
          : <td key={i} className={`py-2.5 pr-5 align-top ${typeof value === "string" && value.length > 30 ? "min-w-44" : "whitespace-nowrap"}`}>{value}</td>)}</tr>
      ))}</tbody>
    </table></div>
  );
}

export function Pairs({ rows }: { rows: [string, ReactNode][] }) {
  return (
    <dl className="grid gap-x-10 sm:grid-cols-2">
      {rows.map(([term, value]) => (
        <div key={term} className="flex justify-between gap-4 border-t border-line py-2.5"><dt className="text-ink-soft">{term}</dt><dd className="min-w-0 break-words text-right font-semibold">{value}</dd></div>
      ))}
    </dl>
  );
}

export function More({ title, children }: { title: string; children: ReactNode }) {
  return (
    <details className="disclosure mt-5 rounded-xl bg-canvas">
      <summary className="flex min-h-12 cursor-pointer items-center justify-between gap-4 rounded-xl px-4 py-2.5 font-semibold">{title}<ChevronDown size={20} aria-hidden className="shrink-0" /></summary>
      <div className="px-4 pb-4">{children}</div>
    </details>
  );
}
