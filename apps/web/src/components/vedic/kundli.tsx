"use client";
import { useEffect, useState } from "react";
import { SIGNS, byHouse, bySign, inWords, mark, unplaced, type Kundli, type Placement } from "@/lib/kundli";

type Style = "north" | "south";
const SAVED = "astro-chart-style";
const STEP = 15;

/** Northern style, in a 300 by 300 box: the centre of each house's planets, how many fit on each line, and where its sign number goes. */
const DIAMOND = [3, 3, 3], WIDE = [4, 3, 2], NARROW = [1, 2, 2, 2, 1, 1], BOX = [3, 3, 3];
const NORTH: { x: number; y: number; rows: number[]; from: "middle" | "top" | "bottom"; sign: [number, number] }[] = [
  { x: 150, y: 68, rows: DIAMOND, from: "middle", sign: [150, 134] },
  { x: 75, y: 16, rows: WIDE, from: "top", sign: [75, 62] },
  { x: 28, y: 75, rows: NARROW, from: "middle", sign: [62, 75] },
  { x: 75, y: 143, rows: DIAMOND, from: "middle", sign: [134, 150] },
  { x: 28, y: 225, rows: NARROW, from: "middle", sign: [62, 225] },
  { x: 75, y: 284, rows: WIDE, from: "bottom", sign: [75, 238] },
  { x: 150, y: 232, rows: DIAMOND, from: "middle", sign: [150, 166] },
  { x: 225, y: 284, rows: WIDE, from: "bottom", sign: [225, 238] },
  { x: 272, y: 225, rows: NARROW, from: "middle", sign: [238, 225] },
  { x: 225, y: 143, rows: DIAMOND, from: "middle", sign: [166, 150] },
  { x: 272, y: 75, rows: NARROW, from: "middle", sign: [238, 75] },
  { x: 225, y: 16, rows: WIDE, from: "top", sign: [225, 62] },
];
/** Southern style: signs keep their places, clockwise from Aries in the second box of the top row. */
const SOUTH = [[1, 0], [2, 0], [3, 0], [3, 1], [3, 2], [3, 3], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1], [0, 0]];

function lines(planets: Placement[], capacity: number[]): Placement[][] {
  // A narrow house holds up to five planets one below another. Only a fuller one needs pairs.
  const sizes = capacity === NARROW && planets.length <= 5 ? [1, 1, 1, 1, 1] : capacity === BOX && planets.length <= 6 ? [2, 2, 2] : capacity;
  const out: Placement[][] = [];
  let at = 0;
  for (const size of sizes) {
    if (at >= planets.length) break;
    out.push(planets.slice(at, at + size));
    at += size;
  }
  return out;
}

function Planets({ rows, x, y, gap = 26 }: { rows: Placement[][]; x: number; y: number; gap?: number }) {
  return rows.map((row, r) => row.map((p, i) => {
    const { text, retrograde } = mark(p);
    return (
      <text key={p.name} x={x + (i - (row.length - 1) / 2) * gap} y={y + r * STEP} textAnchor="middle" dominantBaseline="central" fontSize="12.5" fontWeight="600" fill="currentColor">
        {text}{retrograde && <tspan fontSize="8" dy="-4">R</tspan>}
      </text>
    );
  }));
}

function North({ kundli }: { kundli: Kundli }) {
  return (
    <>
      <path d="M1 1H299V299H1ZM1 1L299 299M299 1L1 299M150 1L299 150L150 299L1 150Z" fill="none" stroke="currentColor" strokeWidth="1.2" />
      {byHouse(kundli)!.map((house, i) => {
        const place = NORTH[i];
        const rows = lines(house.planets, place.rows);
        const height = (rows.length - 1) * STEP;
        const y = place.from === "top" ? place.y : place.from === "bottom" ? place.y - height : place.y - height / 2;
        // Against the bottom edge the longest line belongs lowest, where the house is widest.
        return (
          <g key={i}>
            <text x={place.sign[0]} y={place.sign[1]} textAnchor="middle" dominantBaseline="central" fontSize="10" className="fill-amber-800">{house.sign + 1}</text>
            <Planets rows={place.from === "bottom" ? [...rows].reverse() : rows} x={place.x} y={y} />
          </g>
        );
      })}
    </>
  );
}

function South({ kundli }: { kundli: Kundli }) {
  return (
    <>
      {bySign(kundli).map((planets, sign) => {
        const [column, row] = SOUTH[sign];
        const x = 1 + column * 74.5, y = 1 + row * 74.5;
        const first = kundli.first === SIGNS[sign];
        return (
          <g key={sign}>
            <rect x={x} y={y} width="74.5" height="74.5" className={first ? "fill-gold/20" : "fill-none"} stroke="currentColor" strokeWidth="1.2" />
            <text x={x + 5} y={y + 10} fontSize="9" className="fill-amber-800">{SIGNS[sign].slice(0, 3)}</text>
            {first && <text x={x + 69} y={y + 10} fontSize="9" fontWeight="700" textAnchor="end" fill="currentColor">Asc</text>}
            <Planets rows={lines(planets, BOX)} gap={planets.length > 6 ? 23 : 28} x={x + 37} y={y + 26} />
          </g>
        );
      })}
    </>
  );
}

export function KundliChart({ kundli, style }: { kundli: Kundli; style: Style }) {
  const missing = unplaced(kundli);
  const north = byHouse(kundli) !== null && (style === "north" || !!kundli.houses);
  return (
    <figure className="min-w-0">
      <figcaption className="mb-2 text-sm"><span className="font-semibold">{kundli.title}</span>{kundli.note && <span className="text-slate-500"> · {kundli.note}</span>}</figcaption>
      <svg viewBox="0 0 300 300" role="img" aria-label={inWords(kundli)} className="block w-full max-w-md bg-white text-midnight">
        {north ? <North kundli={kundli} /> : <South kundli={kundli} />}
      </svg>
      {!north && !kundli.first && <p className="mt-2 text-xs leading-5 text-slate-600">Signs only. Houses need a more exact birth time.</p>}
      {missing.length > 0 && <p className="mt-1 text-xs leading-5 text-slate-600">Not drawn, because the birth time decides the sign: {missing.join(", ")}.</p>}
    </figure>
  );
}

/** Charts side by side, with one switch for the drawing style. The choice is remembered on this device. */
export function KundliCharts({ charts, large = false }: { charts: Kundli[]; large?: boolean }) {
  const [style, setStyle] = useState<Style>("north");
  useEffect(() => {
    try { if (localStorage.getItem(SAVED) === "south") setStyle("south"); } catch { /* Storage can be blocked. */ }
  }, []);
  function choose(next: Style) {
    setStyle(next);
    try { localStorage.setItem(SAVED, next); } catch { /* The choice then lasts for this page. */ }
  }
  return (
    <div>
      {charts.some((c) => c.first && !c.houses) && (
        <div role="group" aria-label="Chart style" className="mb-5 inline-flex rounded-full border border-slate-300 p-1 text-sm">
          {(["north", "south"] as const).map((s) => (
            <button key={s} aria-pressed={style === s} onClick={() => choose(s)} className={`rounded-full px-4 py-1.5 ${style === s ? "bg-midnight text-white" : "text-slate-700"}`}>{s === "north" ? "North Indian" : "South Indian"}</button>
          ))}
        </div>
      )}
      <div className={`grid gap-8 ${large ? "sm:grid-cols-2" : "sm:grid-cols-2 xl:grid-cols-3"}`}>{charts.map((c) => <KundliChart key={c.title} kundli={c} style={style} />)}</div>
      <p className="mt-4 text-xs leading-5 text-slate-500">Su Sun, Mo Moon, Ma Mars, Me Mercury, Ju Jupiter, Ve Venus, Sa Saturn, Ra Rahu, Ke Ketu. R marks a planet moving backwards. In the North Indian style the small number is the sign, from 1 for Aries, and the top middle box is the first house.</p>
    </div>
  );
}
