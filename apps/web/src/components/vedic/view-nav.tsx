"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { LinkPending } from "@/components/link-pending";
import { useSlider } from "@/components/use-slider";

/** The views of a profile. The highlight moves at once, before the new view has loaded. */
export function ViewNav({ base, views, current }: { base: string; views: readonly (readonly [string, string])[]; current: string }) {
  const [chosen, setChosen] = useState(current);
  useEffect(() => setChosen(current), [current]);
  const { track, marker } = useSlider(chosen);
  useEffect(() => {
    // On a phone the row scrolls sideways. Bring the current view into sight without moving the page.
    const row = track.current?.parentElement, item = track.current?.querySelector<HTMLElement>('[data-active="true"]');
    if (row && item) row.scrollTo({ left: item.offsetLeft - (row.clientWidth - item.offsetWidth) / 2 });
  }, [chosen, track]);
  return (
    <nav aria-label="Vedic profile" className="-mx-5 overflow-x-auto px-5 py-1 sm:mx-0 sm:px-1">
      <div ref={track} className="relative flex w-max gap-1 rounded-full bg-white p-1">
        <span aria-hidden style={marker} className="absolute left-0 top-0 rounded-full bg-gold" />
        {views.map(([key, label]) => (
          <Link key={key} href={`${base}?view=${key}`} scroll={false} aria-current={chosen === key ? "page" : undefined} data-active={chosen === key} onClick={(e) => { if (!e.metaKey && !e.ctrlKey && !e.shiftKey) setChosen(key); }}
            className={`relative flex min-h-11 items-center whitespace-nowrap rounded-full px-4 font-medium transition-colors duration-200 ${chosen === key ? "text-ink" : "text-ink-soft hover:text-ink"}`}>{label}<LinkPending className="right-0 top-0" /></Link>
        ))}
      </div>
    </nav>
  );
}
