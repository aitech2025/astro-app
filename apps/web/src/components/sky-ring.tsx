"use client";
import { useState } from "react";
import type { ChartPlanet, Movement } from "@/lib/types";
import { useSlider } from "./use-slider";

const SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"];
const SHORT: Record<string, string> = { Sun: "Su", Moon: "Mo", Mars: "Ma", Mercury: "Me", Jupiter: "Ju", Venus: "Ve", Saturn: "Sa", Rahu: "Ra", Ketu: "Ke" };
const LANES = [181, 147, 113];
/** Two planet marks need this much room between their centres. */
const ROOM = 34;
const C = 240;
const at = (degrees: number, radius: number) => {
  const a = (degrees - 90) * Math.PI / 180;
  return `${(C + radius * Math.cos(a)).toFixed(2)} ${(C + radius * Math.sin(a)).toFixed(2)}`;
};

type Spot = { name: string; angle: number; radius: number };

/** Put planets that stand close together on different tracks. They keep their own angle. */
function lanes(planets: { name: string; angle: number }[]): Spot[] {
  const placed: Spot[] = [];
  for (const p of [...planets].sort((a, b) => a.angle - b.angle)) {
    const gap = (radius: number) => Math.min(Infinity, ...placed.filter((q) => q.radius === radius).map((q) => Math.abs(((p.angle - q.angle + 540) % 360) - 180) * Math.PI / 180 * radius));
    const free = LANES.find((r) => gap(r) >= ROOM);
    placed.push({ ...p, radius: free ?? LANES.reduce((best, r) => (gap(r) > gap(best) ? r : best)) });
  }
  return placed;
}

function birthSpots(planets: ChartPlanet[]): Spot[] {
  return lanes(planets.map((p) => {
    const first = SIGNS.indexOf(p.possible_signs[0]);
    // Two possible signs: draw it on the line between them.
    return { name: p.name, angle: p.longitude ?? first * 30 + 15 * p.possible_signs.length };
  }));
}

/** Only the sign is known for today's sky, so planets are spread evenly inside it. */
function todaySpots(movements: Movement[]): Spot[] {
  return movements.map((m) => {
    const same = movements.filter((o) => o.sign === m.sign);
    return { name: m.planet, angle: SIGNS.indexOf(m.sign) * 30 + 30 * (same.indexOf(m) + 1) / (same.length + 1), radius: LANES[same.indexOf(m) % LANES.length] };
  });
}

export function SkyRing({ planets, rising, movements, today }: { planets: ChartPlanet[]; rising: string | null; movements: Movement[]; today: string }) {
  const [view, setView] = useState<"birth" | "today">("birth");
  const [chosen, setChosen] = useState("Moon");
  const { track, marker } = useSlider(view);
  const birth = birthSpots(planets);
  const now = todaySpots(movements);
  const planet = planets.find((p) => p.name === chosen)!;
  const moved = movements.find((m) => m.planet === chosen);
  const [title, lines] = view === "birth"
    ? [planet.possible_signs.join(" or "), planet.longitude === null ? ["Exact place needs", "a birth time"]
      : [`${(planet.longitude % 30).toFixed(1)}°${planet.house ? `, house ${planet.house}` : ""}`, planet.nakshatra ?? ""]]
    : [moved?.sign ?? "Not shown", [moved?.house ? `House ${moved.house} from yours` : "", ""]];

  return (
    <div>
      {movements.length > 0 && (
        <div ref={track} role="group" aria-label="Which sky to show" className="relative mx-auto mb-4 flex w-fit rounded-full bg-canvas p-1">
          <span aria-hidden style={marker} className="absolute left-0 top-0 rounded-full bg-white shadow-[0_1px_3px_rgb(14_34_48/.18)]" />
          {([["birth", "At birth"], ["today", today]] as const).map(([id, text]) => (
            <button key={id} type="button" aria-pressed={view === id} data-active={view === id} onClick={() => setView(id)}
              className={`relative min-h-11 rounded-full px-5 font-semibold transition-colors duration-200 ${view === id ? "text-ink" : "text-ink-soft"}`}>{text}</button>
          ))}
        </div>
      )}
      <svg viewBox="0 0 480 480" className="mx-auto block w-full max-w-[30rem] select-none" aria-hidden>
        <circle cx={C} cy={C} r="200" fill="#C9E2EC" />
        {SIGNS.map((sign, i) => {
          const middle = i * 30 + 15;
          const flip = middle > 90 && middle < 270;
          const isRising = sign === rising;
          return (
            <g key={sign}>
              {isRising && <path d={`M${at(i * 30, 200)}A200 200 0 0 1 ${at(i * 30 + 30, 200)}L${C} ${C}Z`} fill="#FFDF9A" />}
              <path d={`M${at(i * 30, 200)}L${at(i * 30, 96)}`} stroke="#fff" strokeWidth="2" />
              <text transform={`translate(${at(middle, 219)}) rotate(${flip ? middle + 180 : middle})`} textAnchor="middle" dominantBaseline="central"
                fontSize="16" fontWeight={isRising ? 700 : 500} fill={isRising ? "#0E2230" : "#465C69"}>{sign}</text>
            </g>
          );
        })}
        <circle cx={C} cy={C} r="96" fill="#fff" />
        <g key={`${view}${chosen}`} textAnchor="middle" fill="#0E2230">
          <text className="roll" x={C} y="203" fontSize="17" fill="#465C69">{chosen}</text>
          <text className="roll" x={C} y="237" fontSize={title.length > 12 ? 17 : 27} fontWeight="650">{title}</text>
          <text className="roll" x={C} y="264" fontSize="15">{lines[0]}</text>
          <text className="roll" x={C} y="285" fontSize="15" fill="#465C69">{lines[1]}</text>
        </g>
        <g transform={`translate(${C} ${C})`}>
          {birth.map((spot, i) => {
            const today = now.find((n) => n.name === spot.name);
            const { radius, angle } = view === "today" && today ? today : spot;
            // Go round the shorter way.
            const turn = spot.angle + ((angle - spot.angle + 540) % 360) - 180;
            const hidden = view === "today" && !today;
            const on = spot.name === chosen;
            return (
              <g key={spot.name} onClick={() => setChosen(spot.name)} style={{ cursor: "pointer", opacity: hidden ? 0 : 1, pointerEvents: hidden ? "none" : undefined,
                transform: `rotate(${turn}deg) translateY(${-radius}px) rotate(${-turn}deg)`,
                transition: `transform .75s var(--settle) ${i * 45}ms, opacity .3s`, animation: `to-place .9s var(--settle) ${150 + i * 55}ms backwards` }}>
                <circle r="21" fill="transparent" />
                <circle r="16" fill={on ? "#F7AB0A" : "#0E2230"} style={{ transition: "fill .2s" }} />
                <text textAnchor="middle" dominantBaseline="central" fontSize="15" fontWeight="650" fill={on ? "#0E2230" : "#fff"}>{SHORT[spot.name]}</text>
              </g>
            );
          })}
        </g>
      </svg>
      <div role="group" aria-label="Choose a planet" className="mx-auto mt-5 flex max-w-[30rem] flex-wrap justify-center gap-1.5">
        {planets.map((p) => (
          <button key={p.name} type="button" aria-pressed={p.name === chosen} onClick={() => setChosen(p.name)}
            className={`min-h-11 rounded-full px-3.5 text-base font-medium transition-colors duration-200 ${p.name === chosen ? "bg-gold text-ink" : "bg-canvas text-ink-soft hover:text-ink"}`}>{p.name}</button>
        ))}
      </div>
      <p className="sr-only" aria-live="polite">{`${chosen}: ${title}. ${lines.filter(Boolean).join(planet.longitude === null ? " " : ". ")}`}</p>
      <p className="mt-4 text-center text-ink-soft">{view === "today" ? "Placed by sign only, without Rahu and Ketu. Today's sky does not change the readings below."
        : rising ? `The gold part is ${rising}, the sign that was rising.` : "The rising sign needs a birth time."}</p>
    </div>
  );
}
