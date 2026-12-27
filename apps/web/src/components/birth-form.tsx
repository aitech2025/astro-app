"use client";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { send } from "@/lib/send";
import type { BirthProfile, Place, Precision, Reading, Relationship } from "@/lib/types";

const field = "mt-2 w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-base";
const label = "block text-sm font-medium text-slate-800";
const PRECISIONS: { value: Precision; text: string }[] = [
  { value: "exact", text: "Yes, to the minute" },
  { value: "rounded", text: "Yes, but it may be rounded" },
  { value: "approximate", text: "Only roughly" },
  { value: "unknown", text: "No, I don't know it" },
];
const RELATIONSHIPS: { value: Relationship; text: string }[] = [
  { value: "self", text: "Me" }, { value: "family", text: "A family member" },
  { value: "friend", text: "A friend" }, { value: "other", text: "Someone else" },
];
const MARGINS = [15, 30, 60, 120, 180, 360];

export function BirthForm({ profile, latestBirthDate, hasOwnProfile }: { profile?: BirthProfile; latestBirthDate: string; hasOwnProfile: boolean }) {
  const router = useRouter();
  const [name, setName] = useState(profile?.display_name ?? "");
  const [relationship, setRelationship] = useState<Relationship>(profile?.relationship ?? (hasOwnProfile ? "family" : "self"));
  const [date, setDate] = useState(profile?.birth_date ?? "");
  const [precision, setPrecision] = useState<Precision | null>(profile?.time_precision ?? null);
  const [time, setTime] = useState(profile?.local_birth_time?.slice(0, 5) ?? "");
  const [margin, setMargin] = useState(profile?.time_uncertainty_minutes ?? 30);
  const [fold, setFold] = useState<number | null>(profile?.dst_fold ?? null);
  const [askFold, setAskFold] = useState(profile?.dst_fold != null);
  const [place, setPlace] = useState<Place | null>(profile?.place ?? null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // A clock-change choice belongs to one date, time and place.
  const forgetFold = () => { setFold(null); setAskFold(false); };

  async function save(event: React.FormEvent) {
    event.preventDefault();
    if (!place) return setError("Choose the place of birth from the list.");
    if (!precision) return setError("Tell us whether you know the time of birth.");
    setBusy(true);
    setError("");
    const known = precision !== "unknown";
    const body = {
      display_name: name.trim(), relationship, birth_date: date, time_precision: precision,
      local_birth_time: known ? time : null, time_uncertainty_minutes: precision === "approximate" ? margin : null,
      dst_fold: known ? fold : null, place,
    };
    const saved = await send<BirthProfile>(profile ? "PATCH" : "POST", profile ? `birth-profiles/${profile.id}` : "birth-profiles", body);
    if ("error" in saved) {
      if (saved.error.includes("occurs twice")) setAskFold(true);
      setError(saved.error);
      setBusy(false);
      return;
    }
    const reading = await send<Reading>("POST", `birth-profiles/${saved.data.id}/readings`);
    // The details are saved either way, so a failed reading can be retried from the profile page.
    router.push("error" in reading ? "/profile?reading=failed" : `/readings/${reading.data.id}`);
    router.refresh();
  }

  return (
    <form onSubmit={save} className="mt-8 max-w-xl space-y-6 rounded-2xl border bg-white p-6">
      <label className={label}>Name
        <input className={field} value={name} onChange={(e) => setName(e.target.value)} required maxLength={100} autoComplete="off" />
      </label>
      <label className={label}>Who is this for?
        <select className={field} value={relationship} onChange={(e) => setRelationship(e.target.value as Relationship)}>
          {RELATIONSHIPS.filter((r) => r.value !== "self" || !hasOwnProfile).map((r) => <option key={r.value} value={r.value}>{r.text}</option>)}
        </select>
      </label>
      <label className={label}>Date of birth
        <input className={field} type="date" value={date} min="1900-01-01" max={latestBirthDate} required
          onChange={(e) => { setDate(e.target.value); forgetFold(); }} />
        <span className="mt-1 block text-xs font-normal text-slate-500">Astro is for people aged 18 or over.</span>
      </label>
      <PlaceSearch place={place} onChange={(p) => { setPlace(p); forgetFold(); }} />
      <fieldset>
        <legend className={label}>Do you know the time of birth?</legend>
        <div className="mt-2 grid gap-2 sm:grid-cols-2">
          {PRECISIONS.map((p) => (
            <label key={p.value} className={`flex cursor-pointer items-center gap-3 rounded-xl border px-4 py-3 text-sm ${precision === p.value ? "border-amber-600 bg-amber-50" : "border-slate-300"}`}>
              <input type="radio" name="precision" className="accent-amber-700" checked={precision === p.value} onChange={() => setPrecision(p.value)} />{p.text}
            </label>
          ))}
        </div>
        {precision === "unknown" && (
          <p className="mt-3 rounded-xl bg-slate-50 p-3 text-sm leading-6 text-slate-600">
            That&apos;s fine. We never guess a time. You will see most planet positions, but career and money usually need one.
            A birth certificate or hospital record often has it.
          </p>
        )}
      </fieldset>
      {precision && precision !== "unknown" && (
        <label className={label}>Time of birth
          <input className={field} type="time" value={time} required onChange={(e) => { setTime(e.target.value); forgetFold(); }} />
          <span className="mt-1 block text-xs font-normal text-slate-500">The clock time at the place of birth.</span>
        </label>
      )}
      {precision === "approximate" && (
        <label className={label}>How far off could it be?
          <select className={field} value={margin} onChange={(e) => setMargin(Number(e.target.value))}>
            {[...new Set([...MARGINS, margin])].sort((a, b) => a - b).map((m) => (
              <option key={m} value={m}>{m < 60 ? `${m} minutes` : `${m / 60} hour${m === 60 ? "" : "s"}`} either way</option>
            ))}
          </select>
        </label>
      )}
      {askFold && precision !== "unknown" && (
        <label className={label}>The clocks went back that day. Which one was it?
          <select className={field} value={fold ?? ""} required onChange={(e) => setFold(Number(e.target.value))}>
            <option value="" disabled>Choose one</option>
            <option value={0}>The first time, before the clocks changed</option>
            <option value={1}>The second time, after the clocks changed</option>
          </select>
        </label>
      )}
      {error && <p role="alert" className="rounded-xl bg-red-50 p-3 text-sm text-red-800">{error}</p>}
      <button disabled={busy} className="w-full rounded-full bg-midnight px-5 py-3 text-sm font-semibold text-white disabled:opacity-60">
        {busy ? "Preparing your reading…" : "Save and see the reading"}
      </button>
      <p className="text-xs leading-5 text-slate-500">
        Saved to your account only. You can delete it at any time from your profile. Place names from{" "}
        <a className="underline" href="https://www.geonames.org">GeoNames</a> (<a className="underline" href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).
      </p>
    </form>
  );
}

function PlaceSearch({ place, onChange }: { place: Place | null; onChange: (place: Place | null) => void }) {
  const [text, setText] = useState("");
  const [found, setFound] = useState<(Place & { id: number })[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    setFound(null);
    setError("");
    if (text.trim().length < 2) return;
    let current = true;
    const timer = setTimeout(async () => {
      const reply = await send<(Place & { id: number })[]>("GET", `places?q=${encodeURIComponent(text.trim())}`);
      if (!current) return;
      if ("error" in reply) setError(reply.error);
      else setFound(reply.data);
    }, 250);
    return () => { current = false; clearTimeout(timer); };
  }, [text]);

  if (place) {
    return (
      <div>
        <span className={label}>Place of birth</span>
        <div className="mt-2 flex items-center justify-between gap-4 rounded-xl border border-amber-600 bg-amber-50 px-4 py-3">
          <div className="text-sm"><p className="font-medium">{place.label}</p>
            <p className="mt-1 text-xs text-slate-600">Local time used: {place.iana_timezone.replaceAll("_", " ")}</p></div>
          <button type="button" className="text-sm font-medium underline" onClick={() => { setText(""); onChange(null); }}>Change</button>
        </div>
      </div>
    );
  }
  return (
    <div>
      <label className={label}>Place of birth
        <input className={field} value={text} onChange={(e) => setText(e.target.value)} placeholder="Town or city" autoComplete="off" />
      </label>
      <div aria-live="polite">
        {error && <p className="mt-2 text-sm text-red-800">{error}</p>}
        {found?.length === 0 && <p className="mt-2 text-sm text-slate-600">No match. Try the nearest larger town.</p>}
        {found && found.length > 0 && (
          <ul className="mt-2 max-h-64 divide-y overflow-auto rounded-xl border bg-white">
            {found.map(({ id, ...option }) => (
              <li key={id}><button type="button" className="w-full px-4 py-3 text-left text-sm hover:bg-amber-50 focus:bg-amber-50" onClick={() => onChange(option)}>{option.label}</button></li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
