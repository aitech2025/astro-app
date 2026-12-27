import type { ReactNode } from "react";
import { ChevronDown } from "lucide-react";

export type Tone = "good" | "mixed" | "care" | "plain";
const TONE: Record<Tone, string> = { good: "bg-good-pale text-good", mixed: "bg-gold-pale text-gold-deep", care: "bg-care-pale text-care", plain: "bg-canvas text-ink-soft" };

export const primary = "btn btn-primary";
export const secondary = "btn btn-secondary";
export const danger = "btn btn-danger";

export function PageTitle({ title, children, aside }: { title: ReactNode; children?: ReactNode; aside?: ReactNode }) {
  return (
    <div className="mb-8 flex flex-wrap items-end justify-between gap-x-8 gap-y-4">
      <div className="min-w-0 max-w-2xl">
        <h1 className="display break-words text-[clamp(2rem,1.4rem+2.6vw,3.25rem)]">{title}</h1>
        {children && <div className="mt-3 text-pretty text-lg leading-7 text-ink-soft">{children}</div>}
      </div>
      {aside}
    </div>
  );
}

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-card bg-white p-5 sm:p-7 ${className}`}>{children}</div>;
}

export function Section({ title, aside, children }: { title: string; aside?: ReactNode; children: ReactNode }) {
  return (
    <section className="reveal mt-6 rounded-card bg-white p-5 sm:p-7">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3"><h2 className="heading text-2xl">{title}</h2>{aside}</div>
      {children}
    </section>
  );
}

export function Pill({ tone = "plain", children }: { tone?: Tone; children: ReactNode }) {
  return <span className={`inline-flex items-center rounded-full px-3 py-1 text-base font-semibold ${TONE[tone]}`}>{children}</span>;
}

export function Note({ tone = "mixed", alert = false, className = "", children }: { tone?: Tone; alert?: boolean; className?: string; children: ReactNode }) {
  return <p role={alert ? "alert" : undefined} className={`rounded-xl px-4 py-3 leading-6 ${TONE[tone]} ${alert ? "panel-in" : ""} ${className}`}>{children}</p>;
}

/** Short facts in a ruled grid. Wrap several <Fact> in it. */
export function Facts({ children, className = "sm:grid-cols-3" }: { children: ReactNode; className?: string }) {
  return <dl className={`grid gap-x-6 ${className}`}>{children}</dl>;
}

export function Fact({ term, children }: { term: string; children: ReactNode }) {
  return <div className="border-t border-line py-3"><dt className="text-base text-ink-soft">{term}</dt><dd className="mt-0.5 text-lg font-semibold leading-6">{children}</dd></div>;
}

export function DataTable({ head, rows, caption }: { head: string[]; rows: ReactNode[][]; caption?: string }) {
  return (
    <div className="mt-2 overflow-x-auto" tabIndex={0} role="group" aria-label={caption ?? head.join(", ")}>
      <table className="w-full whitespace-nowrap text-base tabular-nums">
        <thead><tr>{head.map((h) => <th key={h} scope="col" className="py-2 pr-5 text-left font-medium text-ink-soft">{h}</th>)}</tr></thead>
        <tbody>{rows.map((row, i) => (
          <tr key={i} className="border-t border-line transition-colors hover:bg-canvas/60">
            {row.map((value, j) => <td key={j} className={`py-2.5 pr-5 text-left ${j === 0 ? "font-semibold" : ""}`}>{value}</td>)}
          </tr>
        ))}</tbody>
      </table>
    </div>
  );
}

export function Disclosure({ title, open, children }: { title: string; open?: boolean; children: ReactNode }) {
  return (
    <details open={open} className="disclosure mt-6 rounded-card bg-white">
      <summary className="heading flex cursor-pointer items-center justify-between gap-4 rounded-card p-5 text-xl sm:px-7">{title}<ChevronDown size={22} className="shrink-0" aria-hidden /></summary>
      <div className="px-5 pb-6 sm:px-7">{children}</div>
    </details>
  );
}
