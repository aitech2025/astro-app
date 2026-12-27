import type { ReactNode } from "react";

/** The pieces that long result pages are made of. */
export function Fact({ term, children }: { term: string; children: ReactNode }) {
  return <div className="rounded-2xl border bg-white p-4"><dt className="text-xs text-slate-500">{term}</dt><dd className="mt-1 text-sm font-medium">{children}</dd></div>;
}

export function Section({ title, aside, children }: { title: string; aside?: ReactNode; children: ReactNode }) {
  return <section className="mt-6 rounded-2xl border bg-white p-5 sm:p-6"><div className="mb-3 flex flex-wrap items-center justify-between gap-3"><h2 className="text-xl font-semibold">{title}</h2>{aside}</div>{children}</section>;
}

/** The first column names the row. Wide tables scroll inside their own box. */
export function Table({ label, head, rows }: { label: string; head: string[]; rows: ReactNode[][] }) {
  return (
    <div className="mt-2 overflow-x-auto" role="region" aria-label={label} tabIndex={0}><table className="w-full text-sm">
      <thead><tr>{head.map((h, i) => <th key={i} scope="col" className="px-3 py-2 text-left align-bottom text-xs font-medium text-slate-500">{h}</th>)}</tr></thead>
      <tbody>{rows.map((row, r) => (
        <tr key={r}>{row.map((value, i) => i === 0
          ? <th key={i} scope="row" className="whitespace-nowrap border-t px-3 py-2 text-left align-top font-medium">{value}</th>
          : <td key={i} className={`border-t px-3 py-2 align-top ${typeof value === "string" && value.length > 30 ? "min-w-44" : "whitespace-nowrap"}`}>{value}</td>)}</tr>
      ))}</tbody>
    </table></div>
  );
}

export function Pairs({ rows }: { rows: [string, ReactNode][] }) {
  return (
    <dl className="grid gap-x-8 text-sm sm:grid-cols-2">
      {rows.map(([term, value]) => (
        <div key={term} className="flex justify-between gap-4 border-t py-2"><dt className="text-slate-500">{term}</dt><dd className="min-w-0 break-words text-right font-medium">{value}</dd></div>
      ))}
    </dl>
  );
}

export function More({ title, children }: { title: string; children: ReactNode }) {
  return <details className="mt-4 rounded-xl border p-4"><summary className="cursor-pointer text-sm font-semibold">{title}</summary><div className="mt-3">{children}</div></details>;
}
