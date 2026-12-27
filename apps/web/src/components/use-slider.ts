"use client";
import { useEffect, useRef, useState, type CSSProperties } from "react";

/** A highlight that glides to the child marked data-active="true". Put `marker` on an absolutely placed element inside `track`. */
export function useSlider(active: string | undefined) {
  const track = useRef<HTMLDivElement>(null);
  const [box, setBox] = useState<{ x: number; y: number; w: number; h: number; moved: boolean } | null>(null);

  useEffect(() => {
    const node = track.current;
    if (!node) return;
    const measure = (moved: boolean) => {
      const target = node.querySelector<HTMLElement>(':scope > [data-active="true"]');
      setBox((was) => (target ? { x: target.offsetLeft, y: target.offsetTop, w: target.offsetWidth, h: target.offsetHeight, moved: moved && was !== null } : null));
    };
    measure(true);
    // The first report repeats what was just measured.
    let first = true;
    const watch = new ResizeObserver(() => { if (first) first = false; else measure(false); });
    watch.observe(node);
    return () => watch.disconnect();
  }, [active]);

  const marker: CSSProperties = box
    ? { width: box.w, height: box.h, transform: `translate(${box.x}px, ${box.y}px)`, transition: box.moved ? "transform .42s var(--settle), width .42s var(--settle), height .42s var(--settle)" : "none" }
    : { opacity: 0 };
  return { track, marker };
}
