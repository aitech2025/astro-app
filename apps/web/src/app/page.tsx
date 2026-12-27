import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { HomeHero } from "@/components/home-hero";
import { Pill, secondary, type Tone } from "@/components/ui";

const EXAMPLE: { system: string; says: string; tone: Tone; how: string }[] = [
  { system: "Parāśari", says: "Mostly favourable", tone: "good", how: "Reads the signs, houses and planets at birth." },
  { system: "KP", says: "Take care", tone: "care", how: "Divides the sky more finely and looks at who rules each part." },
  { system: "Praśna", says: "Not built yet", tone: "plain", how: "Will answer from the moment you ask a question." },
];

export default function Home() {
  return (
    <AppShell>
      <HomeHero />
      <section className="reveal mt-16 rounded-card bg-white p-5 sm:p-9">
        <h2 className="display max-w-3xl text-[clamp(1.6rem,1.2rem+1.6vw,2.4rem)]">Each tradition answers on its own. Then you get one reading.</h2>
        <p className="mt-3 max-w-xl text-ink-soft">When they disagree, Astro says so. This example shows how a career reading comes together.</p>
        <div className="mt-8 grid items-center gap-x-10 gap-y-6 lg:grid-cols-[1fr_auto]">
          <ul>
            {EXAMPLE.map((e) => (
              <li key={e.system} className="grid gap-x-6 gap-y-1 border-t border-line py-4 sm:grid-cols-[7rem_1fr_auto] sm:items-center">
                <span className="heading text-xl">{e.system}</span><span className="text-ink-soft">{e.how}</span><span><Pill tone={e.tone}>{e.says}</Pill></span>
              </li>
            ))}
          </ul>
          <div className="on-dark rounded-card bg-ink p-7 text-white lg:w-64">
            <p className="text-sky">Your reading</p>
            <p className="display mt-1 text-4xl text-gold">Mixed</p>
            <p className="mt-3 leading-6 text-sky">The two that answered do not fully agree.</p>
          </div>
        </div>
      </section>
      <section className="reveal mt-6 grid gap-6 md:grid-cols-2">
        <div className="rounded-card bg-sky p-5 sm:p-9">
          <h2 className="heading text-2xl">Come back to a reading</h2>
          <p className="mb-6 mt-2">Every reading is kept as it was on the day you made it.</p>
          <Link href="/predictions" className={secondary}>See saved readings</Link>
        </div>
        <div className="rounded-card bg-gold-pale p-5 sm:p-9">
          <h2 className="heading text-2xl">Don&apos;t know the time of birth?</h2>
          <p className="mt-2">Leave it out. Astro never guesses one. You will still see most planet positions, though career and money usually need a time.</p>
        </div>
      </section>
    </AppShell>
  );
}
