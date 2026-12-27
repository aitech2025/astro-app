"use client";
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import type { Precision } from "@/lib/types";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const STARTS = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365];
const TRACK = 133;
const DAY = 1440;

const at = (degrees: number, radius: number) => {
  const a = (degrees - 90) * Math.PI / 180;
  // Rounded so the server and the browser write the same number.
  return { x: +(200 + radius * Math.cos(a)).toFixed(2), y: +(200 + radius * Math.sin(a)).toFixed(2) };
};
/** Noon is at the top and midnight at the bottom, so the sun is high by day and low by night. */
const minuteAngle = (minutes: number) => (minutes - 720) / DAY * 360;
const toMinutes = (time: string) => Number(time.slice(0, 2)) * 60 + Number(time.slice(3, 5));
const toTime = (minutes: number) => `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;

function arc(from: number, to: number, radius: number): string {
  const a = at(from, radius), b = at(to, radius);
  return `M${a.x} ${a.y}A${radius} ${radius} 0 ${to - from > 180 ? 1 : 0} 1 ${b.x} ${b.y}`;
}

/** The nearest turn to the new angle, so the dial never spins the long way round. */
function useNearest(angle: number): number {
  const [shown, setShown] = useState(angle);
  const last = useRef(angle);
  useEffect(() => {
    const step = (((angle - last.current) % 360) + 540) % 360 - 180;
    last.current += step;
    setShown(last.current);
  }, [angle]);
  return shown;
}

type Props = {
  /** YYYY-MM-DD and HH:MM, as typed. Empty means not given yet. */
  date?: string; time?: string;
  precision?: Precision | null; margin?: number;
  /** A line under the time, such as the place. */
  note?: string;
  busy?: boolean; small?: boolean; className?: string;
  /** Makes the sun a control that can be dragged or moved with the arrow keys. */
  onTime?: (time: string) => void;
};

/**
 * A birth moment as a dial. The outer ring is the year, turned so that the date is at the top.
 * The inner ring is the clock at the place of birth. It shows only what was entered: no planet is calculated here.
 */
export function MomentDial({ date, time, precision, margin = 0, note, busy = false, small = false, className = "", onTime }: Props) {
  const svg = useRef<SVGSVGElement>(null);
  const [dragging, setDragging] = useState(false);
  const valid = /^\d{4}-\d{2}-\d{2}$/.test(date ?? "") ? date! : "";
  const month = valid ? Number(valid.slice(5, 7)) - 1 : 0;
  const day = valid ? Number(valid.slice(8, 10)) : 1;
  const year = useNearest(-(STARTS[month] + day - 0.5) / 365 * 360);

  const unknown = precision === "unknown";
  const hasTime = !unknown && /^\d{2}:\d{2}/.test(time ?? "");
  const minutes = hasTime ? toMinutes(time!) : 720;
  const angle = minuteAngle(minutes);
  const sun = useNearest(angle);
  const spread = precision === "approximate" ? Math.min(margin / DAY * 360, 179) : 0;

  function follow(event: PointerEvent) {
    const box = svg.current!.getBoundingClientRect();
    const degrees = Math.atan2(event.clientX - box.left - box.width / 2, -(event.clientY - box.top - box.height / 2)) * 180 / Math.PI;
    onTime!(toTime((Math.round((degrees / 360 * DAY + 720) / 5) * 5 + DAY) % DAY));
  }
  function onKeyDown(event: KeyboardEvent) {
    const step = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5, PageUp: 60, PageDown: -60 }[event.key];
    if (!step) return;
    event.preventDefault();
    onTime!(toTime((minutes + step + DAY) % DAY));
  }

  const dateLabel = valid ? `${day} ${MONTHS[month]} ${valid.slice(0, 4)}` : "no date yet";
  const timeLabel = unknown ? "time not known" : hasTime ? time!.slice(0, 5) : "no time yet";
  return (
    <svg ref={svg} viewBox="0 0 400 400" className={`block select-none ${className}`} role={onTime ? "group" : "img"}
      aria-label={`Birth moment: ${dateLabel}, ${timeLabel}`}>
      <circle cx="200" cy="200" r="198" fill="#fff" />
      <g className={busy ? "turning" : undefined} style={{ transformOrigin: "200px 200px" }}>
        <g style={{ transform: `rotate(${year}deg)`, transformOrigin: "200px 200px", transition: "transform .9s var(--settle)" }}>
          {MONTHS.map((name, i) => {
            const middle = (STARTS[i] + STARTS[i + 1]) / 2 / 365 * 360;
            const start = STARTS[i] / 365 * 360;
            const a = at(start, 197), b = at(start, 156), label = at(middle, 176);
            return (
              <g key={name}>
                {valid && i === month && <path d={arc(start, STARTS[i + 1] / 365 * 360, 177)} fill="none" stroke="#FFEDC4" strokeWidth="46" />}
                <path d={`M${a.x} ${a.y}L${b.x} ${b.y}`} stroke="#9FB2BC" strokeWidth={small ? 3 : 1.25} />
                {!small && <text x={label.x} y={label.y} transform={`rotate(${middle.toFixed(2)} ${label.x} ${label.y})`} textAnchor="middle" dominantBaseline="central"
                  fontSize="16" fontWeight="600" fill={valid && i === month ? "#0E2230" : "#465C69"}>{name}</text>}
              </g>
            );
          })}
        </g>
      </g>
      <path d="M200 162l-9 -15h18Z" fill="#0E2230" opacity={valid ? 1 : 0} style={{ transition: "opacity .3s" }} />

      <circle cx="200" cy="200" r="153" fill="#C9E2EC" />
      <path d="M47 200a153 153 0 0 0 306 0Z" fill="#0E2230" />
      {!small && (
        <g fontSize="13.5" fontWeight="600" textAnchor="middle" dominantBaseline="central">
          <text x="200" y="98" fill="#0E2230">Noon</text><text x="200" y="303" fill="#C9E2EC">Midnight</text>
          <text x="90" y="188" fill="#0E2230">6 am</text><text x="310" y="188" fill="#0E2230">6 pm</text>
        </g>
      )}
      <circle cx="200" cy="200" r={TRACK} fill="none" stroke={unknown ? "#F7AB0A" : "#7F9AA7"} strokeWidth={unknown ? (small ? 9 : 5) : (small ? 3 : 1.25)}
        strokeDasharray={unknown ? "3 17" : undefined} strokeLinecap="round" style={{ transition: "stroke .3s, stroke-width .3s" }} />
      {spread > 0 && hasTime && <path d={arc(angle - spread, angle + spread, TRACK)} fill="none" stroke="#F7AB0A" strokeOpacity=".5" strokeWidth="24" strokeLinecap="round" />}

      <g style={{ transform: `rotate(${sun}deg)`, transformOrigin: "200px 200px", opacity: hasTime || onTime ? 1 : 0,
        transition: dragging ? "none" : "transform .8s var(--settle), opacity .3s" }}>
        <circle cx="200" cy={200 - TRACK} r={small ? 21 : 15} fill="#F7AB0A" stroke="#0E2230" strokeWidth={small ? 0 : 2} />
        {onTime && (
          <circle cx="200" cy={200 - TRACK} r="24" fill="transparent" className="dial-sun" role="slider" tabIndex={0} aria-label="Time of birth" aria-valuemin={0} aria-valuemax={DAY - 1}
            aria-valuenow={minutes} aria-valuetext={timeLabel} onKeyDown={onKeyDown} style={{ cursor: dragging ? "grabbing" : "grab", touchAction: "none" }}
            onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); setDragging(true); }}
            onPointerMove={(e) => { if (dragging) follow(e); }}
            onPointerUp={() => setDragging(false)} onPointerCancel={() => setDragging(false)} onLostPointerCapture={() => setDragging(false)} />
        )}
      </g>

      <circle cx="200" cy="200" r={small ? 62 : 84} fill="#fff" />
      {!small && (
        <g textAnchor="middle" fill="#0E2230" aria-hidden pointerEvents="none">
          <text key={dateLabel} className="roll" x="200" y={hasTime || unknown ? 181 : 198} fontSize="20" fontWeight="600">{valid ? dateLabel : "Date of birth"}</text>
          {hasTime && <text x="200" y="217" fontSize="35" fontWeight="650" style={{ fontVariantNumeric: "tabular-nums", fontStretch: "112%" }}>{timeLabel}</text>}
          {unknown && <text key="unknown" className="roll" x="200" y="209" fontSize="19" fontWeight="600" fill="#875000">Time not known</text>}
          {!hasTime && !unknown && <text x="200" y="222" fontSize="16" fill="#465C69">and time</text>}
          {note && <text key={note} className="roll" x="200" y="241" fontSize="14.5" fill="#465C69">{note.length > 17 ? `${note.slice(0, 16).trimEnd()}…` : note}</text>}
        </g>
      )}
    </svg>
  );
}
