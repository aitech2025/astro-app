"use client";
import { useState } from "react";
import { send } from "@/lib/send";
import type { DashaPeriod } from "@/lib/vedic";
import { spanText } from "@/lib/words";

const DEEPEST = 5;

/** Vimshottari periods that open level by level, down to the fifth. Each level is fetched when first opened. */
export function DashaTree({ profileId, periods, now }: { profileId: string; periods: DashaPeriod[]; now: string }) {
  return <ul>{periods.map((p) => <Branch key={p.planet} profileId={profileId} period={p} path={[p.planet]} now={now} />)}</ul>;
}

function Branch({ profileId, period, path, now }: { profileId: string; period: DashaPeriod; path: string[]; now: string }) {
  const [open, setOpen] = useState(false);
  const [inside, setInside] = useState<DashaPeriod[]>();
  const [error, setError] = useState("");
  const running = !!period.start && !!period.end && period.start <= now && now < period.end;
  const label = (
    <span className="flex min-w-0 flex-1 flex-wrap items-baseline justify-between gap-x-4">
      <span className="font-medium">{path.join(" / ")}{running && <span className="ml-2 rounded-full bg-amber-100 px-2 py-0.5 text-xs font-medium text-amber-950">Now</span>}</span>
      <span className="text-slate-600">{spanText(period)}</span>
    </span>
  );

  async function toggle() {
    setOpen(!open);
    if (open || inside) return;
    setError("");
    const reply = await send<DashaPeriod[]>("GET", `vedic-profiles/${profileId}/dashas?path=${encodeURIComponent(path.join("/"))}`);
    if ("error" in reply) setError(reply.error);
    else setInside(reply.data);
  }

  return (
    <li className="border-t text-sm">
      {path.length === DEEPEST ? <div className="flex gap-2 py-2.5 pl-5">{label}</div> : (
        <button aria-expanded={open} onClick={toggle} className="flex w-full gap-2 py-2.5 text-left"><span aria-hidden className="w-3 text-slate-500">{open ? "−" : "+"}</span>{label}</button>
      )}
      {open && (
        <div className="border-l-2 border-gold/50 pl-3">
          {error ? <p role="alert" className="py-2 text-red-800">{error}</p>
            : !inside ? <p className="py-2 text-slate-500">Loading…</p>
            : <ul>{inside.map((p) => <Branch key={p.planet} profileId={profileId} period={p} path={[...path, p.planet]} now={now} />)}</ul>}
        </div>
      )}
    </li>
  );
}
