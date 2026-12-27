"use client";
import { useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { useSlider } from "./use-slider";

export type TabItem = { id: string; label: string; hint?: string; content: ReactNode };

/** Tabs with a gliding highlight. Left and right arrows, Home and End move between them. */
export function Tabs({ label, items, start }: { label: string; items: TabItem[]; start?: string }) {
  const [active, setActive] = useState(start ?? items[0].id);
  const [touched, setTouched] = useState(false);
  const base = useId();
  const buttons = useRef(new Map<string, HTMLButtonElement>());
  const { track, marker } = useSlider(active);

  function choose(id: string) { setActive(id); setTouched(true); }
  function onKeyDown(event: KeyboardEvent) {
    const at = items.findIndex((i) => i.id === active);
    const to = { ArrowRight: (at + 1) % items.length, ArrowLeft: (at - 1 + items.length) % items.length, Home: 0, End: items.length - 1 }[event.key];
    if (to === undefined) return;
    event.preventDefault();
    choose(items[to].id);
    buttons.current.get(items[to].id)?.focus();
  }

  return (
    <div>
      <div className="-mx-1 overflow-x-auto p-1">
        <div ref={track} role="tablist" aria-label={label} onKeyDown={onKeyDown} className="relative flex w-max min-w-full gap-1 rounded-2xl bg-canvas p-1">
          <span aria-hidden style={marker} className="absolute left-0 top-0 rounded-xl bg-white shadow-[0_1px_3px_rgb(14_34_48/.18)]" />
          {items.map((item) => (
            <button key={item.id} type="button" role="tab" id={`${base}-${item.id}`} aria-controls={`${base}-${item.id}-panel`}
              aria-selected={item.id === active} data-active={item.id === active} tabIndex={item.id === active ? 0 : -1}
              ref={(node) => { if (node) buttons.current.set(item.id, node); else buttons.current.delete(item.id); }}
              onClick={() => choose(item.id)}
              className={`relative min-h-11 flex-1 whitespace-nowrap rounded-xl px-2.5 py-2 sm:px-4 text-left leading-tight transition-colors duration-200 ${item.id === active ? "text-ink" : "text-ink-soft hover:text-ink"}`}>
              <span className="block font-semibold">{item.label}</span>
              {item.hint && <span className="mt-0.5 block text-sm">{item.hint}</span>}
            </button>
          ))}
        </div>
      </div>
      {items.map((item) => (
        <div key={item.id} role="tabpanel" id={`${base}-${item.id}-panel`} aria-labelledby={`${base}-${item.id}`} hidden={item.id !== active} tabIndex={0}
          className={`mt-5 rounded-lg ${touched ? "panel-in" : ""}`}>{item.content}</div>
      ))}
    </div>
  );
}
