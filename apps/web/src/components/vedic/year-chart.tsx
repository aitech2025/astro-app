"use client";
import { useState } from "react";
import { Table } from "@/components/vedic/blocks";
import { KundliCharts } from "@/components/vedic/kundli";
import { Note, secondary } from "@/components/ui";
import { send } from "@/lib/send";
import type { YearChart } from "@/lib/vedic";
import { dateText, spanText } from "@/lib/words";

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
      <div className="mb-4 grid grid-cols-2 items-center gap-3 sm:flex">
        <button className={secondary} disabled={busy || chart.completed_age === 0} onClick={() => show(chart.year - 1)}>Year before</button>
        <p aria-live="polite" className="heading order-first col-span-2 min-w-32 sm:order-none text-center text-xl"><span key={chart.year} className="roll">{chart.year} to {chart.year + 1}</span></p>
        <button className={secondary} disabled={busy} onClick={() => show(chart.year + 1)}>Year after</button>
      </div>
      {error && <Note tone="care" alert className="mb-4">{error}</Note>}
      <p className="mb-5 max-w-3xl text-ink-soft">
        Begins {dateText(begins.slice(0, 10))} at {begins.slice(11, 16)} (birthplace time), when the Sun returns to where it was at birth, after {chart.completed_age} completed years.
        The Muntha, which moves one sign a year, is in {chart.muntha.sign}, house {chart.muntha.house}.
      </p>
      <KundliCharts large charts={[{ title: `Yearly chart ${chart.year}`, note: "Varshaphal", first: chart.ascendant.sign, planets: chart.planets }]} />
      <h3 className="heading mt-8 text-lg">Periods within the year (Mudda Dasha)</h3>
      <Table label="Mudda Dasha" head={["Planet", "Dates"]} rows={chart.mudda_dasha.map((p) => [p.planet, spanText(p)])} />
      <p className="mt-3 text-ink-soft">Ends {dateText(chart.end)}.</p>
    </div>
  );
}
