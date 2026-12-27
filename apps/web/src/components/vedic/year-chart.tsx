"use client";
import { useState } from "react";
import { Table } from "@/components/vedic/blocks";
import { KundliCharts } from "@/components/vedic/kundli";
import { send } from "@/lib/send";
import type { YearChart } from "@/lib/vedic";
import { dateText, spanText } from "@/lib/words";

const step = "rounded-full border border-slate-300 bg-white px-4 py-2 font-medium text-slate-700 disabled:opacity-60";

/** The yearly chart (Varshaphal), with buttons to move between years. */
export function YearCharts({ profileId, first, timezone }: { profileId: string; first: YearChart; timezone: string }) {
  const [chart, setChart] = useState(first);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function show(year: number) {
    setBusy(true);
    setError("");
    const reply = await send<YearChart>("GET", `vedic-profiles/${profileId}/years/${year}`);
    if ("error" in reply) setError(reply.error);
    else setChart(reply.data);
    setBusy(false);
  }

  const begins = new Date(chart.start).toLocaleString("sv-SE", { timeZone: timezone }); // 2026-01-01 17:35:05
  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center gap-3 text-sm">
        <button className={step} disabled={busy || chart.completed_age === 0} onClick={() => show(chart.year - 1)}>Year before</button>
        <p aria-live="polite" className="font-medium">{chart.year} to {chart.year + 1}</p>
        <button className={step} disabled={busy} onClick={() => show(chart.year + 1)}>Year after</button>
      </div>
      {error && <p role="alert" className="mb-4 text-sm text-red-800">{error}</p>}
      <p className="mb-5 text-sm leading-6 text-slate-600">
        Begins {dateText(begins.slice(0, 10))} at {begins.slice(11, 16)} (birthplace time), when the Sun returns to where it was at birth, after {chart.completed_age} completed years.
        The Muntha, which moves one sign a year, is in {chart.muntha.sign}, house {chart.muntha.house}.
      </p>
      <KundliCharts large charts={[{ title: `Yearly chart ${chart.year}`, note: "Varshaphal", first: chart.ascendant.sign, planets: chart.planets }]} />
      <h3 className="mt-6 text-sm font-semibold">Periods within the year (Mudda Dasha)</h3>
      <Table label="Mudda Dasha" head={["Planet", "Dates"]} rows={chart.mudda_dasha.map((p) => [p.planet, spanText(p)])} />
      <p className="mt-3 text-xs text-slate-500">Ends {dateText(chart.end)}.</p>
    </div>
  );
}
