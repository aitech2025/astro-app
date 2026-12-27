import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { HomeHero } from "@/components/home-hero";
import { Pill, secondary, type Tone } from "@/components/ui";

const EXAMPLE: { area: string; says: string; tone: Tone; why: string }[] = [
  { area: "Career", says: "Mixed", tone: "mixed", why: "Comfort and authority, with some pressure at work." },
  { area: "Money", says: "Mostly favourable", tone: "good", why: "Steady gains, and protection from losses." },
  { area: "Home life", says: "Take care", tone: "care", why: "Some worry or strain at home." },
];

export default function Home() {
  return (
    <AppShell>
      <HomeHero />
      <section className="reveal mt-16 rounded-card bg-white p-5 sm:p-9">
        <h2 className="display max-w-3xl text-[clamp(1.6rem,1.2rem+1.6vw,2.4rem)]">One clear summary, then the reasons behind it.</h2>
        <p className="mt-3 max-w-xl text-ink-soft">When the signs disagree, Astro says so and gives both sides. This example shows part of a reading.</p>
        <ul className="mt-8">
          {EXAMPLE.map((e) => (
            <li key={e.area} className="grid gap-x-6 gap-y-1 border-t border-line py-4 sm:grid-cols-[9rem_1fr_auto] sm:items-center">
              <span className="heading text-xl">{e.area}</span><span className="text-ink-soft">{e.why}</span><span><Pill tone={e.tone}>{e.says}</Pill></span>
            </li>
          ))}
        </ul>
      </section>
      <section className="reveal mt-6 grid gap-6 md:grid-cols-2">
        <div className="rounded-card bg-sky p-5 sm:p-9">
          <h2 className="heading text-2xl">Come back to a reading</h2>
          <p className="mb-6 mt-2">Every reading is kept as it was on the day you made it.</p>
          <Link href="/predictions" className={secondary}>See saved readings</Link>
        </div>
        <div className="rounded-card bg-gold-pale p-5 sm:p-9">
          <h2 className="heading text-2xl">Don&apos;t know the time of birth?</h2>
          <p className="mt-2">Leave it out. Astro never guesses one. You will still see most planet positions, though predictions usually need a time.</p>
        </div>
      </section>
    </AppShell>
  );
}
