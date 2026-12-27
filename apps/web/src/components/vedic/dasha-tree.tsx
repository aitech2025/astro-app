"use client";
import { useState } from "react";
import { send } from "@/lib/send";
import type { DashaPeriod } from "@/lib/vedic";
import { spanText } from "@/lib/words";
import { ChevronDown } from "lucide-react";
import { Now } from "./now";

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
      <span className="font-semibold">{path.join(" / ")}{running && <Now />}</span>
      <span className="tabular-nums text-ink-soft">{spanText(period)}</span>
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
    <li className="border-t border-line">
      {path.length === DEEPEST ? <div className="flex gap-2 py-2.5 pl-7">{label}</div> : (
        <button aria-expanded={open} onClick={toggle} className="flex min-h-12 w-full items-baseline gap-2 rounded-lg py-2.5 text-left transition-colors hover:bg-canvas/60"><ChevronDown size={18} aria-hidden className={`shrink-0 self-center transition-transform duration-300 ease-settle ${open ? "" : "-rotate-90"}`} />{label}</button>
      )}
      {open && (
        <div className="panel-in mb-2 ml-2 border-l-2 border-gold pl-3">
          {error ? <p role="alert" className="py-2 text-care">{error}</p>
            : !inside ? <p className="py-2 text-ink-soft">Loading…</p>
            : <ul>{inside.map((p) => <Branch key={p.planet} profileId={profileId} period={p} path={[...path, p.planet]} now={now} />)}</ul>}
        </div>
      )}
    </li>
  );
}
