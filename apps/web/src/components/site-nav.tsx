"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Compass, Heart, Home, MessageCircle, UserRound } from "lucide-react";
import { LinkPending } from "./link-pending";
import { useSlider } from "./use-slider";

const ITEMS = [
  { href: "/", label: "Home", icon: Home, under: [] },
  { href: "/predictions", label: "Predictions", icon: Compass, under: ["/readings"] },
  { href: "/ask", label: "Ask Astro", icon: MessageCircle, under: [] },
  { href: "/compatibility", label: "Compatibility", icon: Heart, under: [] },
  { href: "/profile", label: "Profile", icon: UserRound, under: ["/vedic"] },
];

function useCurrent(): string | undefined {
  const path = usePathname();
  return ITEMS.find((i) => i.href === path || (i.href !== "/" && [i.href, ...i.under].some((p) => path === p || path.startsWith(`${p}/`))))?.href;
}

export function SiteHeader() {
  const current = useCurrent();
  const { track, marker } = useSlider(current);
  return (
    <header className="sticky top-0 z-20 bg-canvas">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-5 sm:px-8">
        <Link href="/" className="heading flex min-h-11 items-center gap-2.5 text-xl"><Mark />Astro</Link>
        <nav aria-label="Main" className="hidden lg:block">
          <div ref={track} className="relative flex">
            <span aria-hidden style={marker} className="absolute left-0 top-0 rounded-full bg-ink" />
            {ITEMS.map(({ href, label }) => (
              <Link key={href} href={href} aria-current={href === current ? "page" : undefined} data-active={href === current}
                className={`relative rounded-full px-4 py-2.5 text-base font-medium transition-colors duration-300 ${href === current ? "text-white" : "text-ink-soft hover:text-ink"}`}>{label}<LinkPending className="-bottom-1 left-1/2 -translate-x-1/2" /></Link>
            ))}
          </div>
        </nav>
      </div>
    </header>
  );
}

export function TabBar() {
  const current = useCurrent();
  const { track, marker } = useSlider(current);
  return (
    <nav aria-label="Main" className="fixed inset-x-0 bottom-0 z-20 bg-white px-2 pb-[max(.375rem,env(safe-area-inset-bottom))] pt-1.5 shadow-[0_-1px_0_#cbd8de] lg:hidden">
      <div ref={track} className="relative mx-auto grid max-w-md grid-cols-5">
        <span aria-hidden style={marker} className="absolute left-0 top-0 rounded-2xl bg-gold-pale" />
        {ITEMS.map(({ href, label, icon: Icon }) => (
          <Link key={href} href={href} aria-current={href === current ? "page" : undefined} data-active={href === current}
            className={`relative flex min-h-12 flex-col items-center justify-center gap-0.5 text-xs font-medium transition-colors duration-300 ${href === current ? "text-ink" : "text-ink-soft"}`}>
            <Icon size={20} aria-hidden />{label}<LinkPending className="right-3 top-1" />
          </Link>
        ))}
      </div>
    </nav>
  );
}

/** The sun on the horizon: a small version of the birth dial. */
function Mark() {
  return (
    <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden>
      <circle cx="14" cy="14" r="13" fill="#C9E2EC" /><path d="M1 14a13 13 0 0 0 26 0Z" fill="#0E2230" /><circle cx="14" cy="14" r="5" fill="#F7AB0A" />
    </svg>
  );
}
