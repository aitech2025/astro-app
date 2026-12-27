"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { keepMoment } from "@/lib/moment";
import { MomentDial } from "./moment-dial";
import { primary } from "./ui";

export function HomeHero() {
  const router = useRouter();
  const [date, setDate] = useState("");
  const [time, setTime] = useState("");
  return (
    <section className="grid items-center gap-x-12 gap-y-8 lg:grid-cols-[1.05fr_1fr]">
      <div>
        <h1 className="display max-w-xl text-[clamp(2.4rem,1.5rem+3.9vw,4.4rem)]">It starts with the moment you were born</h1>
        <p className="mt-5 max-w-lg text-lg leading-7 text-ink-soft">Astro works out where the planets were, then explains in plain words what they are said to mean for your work, money, home and more.</p>
        <form className="mt-7 max-w-lg" onSubmit={(e) => { e.preventDefault(); keepMoment({ date, time }); router.push("/profile/new"); }}>
          <div className="grid grid-cols-2 gap-3">
            <label className="min-w-0 font-medium">Date of birth
              <input className="field" type="date" value={date} min="1900-01-01" onChange={(e) => setDate(e.target.value)} /></label>
            <label className="min-w-0 font-medium">Time, if you know it
              <input className="field" type="time" value={time} onChange={(e) => setTime(e.target.value)} /></label>
          </div>
          <button className={`${primary} mt-5 w-full sm:w-auto`}>Continue to birth details</button>
        </form>
      </div>
      <figure className="mx-auto w-full max-w-[21rem] sm:max-w-[27rem] lg:max-w-none">
        <MomentDial date={date} time={time} onTime={setTime} className="w-full" />
        <figcaption className="mt-3 text-center text-ink-soft">Drag the sun to set the time.</figcaption>
      </figure>
    </section>
  );
}
