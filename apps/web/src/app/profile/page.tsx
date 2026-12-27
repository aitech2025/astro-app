import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Problem, SignIn, primary, secondary } from "@/components/notices";
import { ProfileActions } from "@/components/profile-actions";
import { read } from "@/lib/api";
import type { BirthProfile } from "@/lib/types";
import { birthText } from "@/lib/words";

const WHOSE: Record<string, string> = { self: "You", family: "Family", friend: "Friend", other: "Someone else" };

export default async function Profile({ searchParams }: { searchParams: Promise<Record<string, string | undefined>> }) {
  const query = await searchParams;
  const profiles = await read<BirthProfile[]>("birth-profiles");
  if (profiles.status === "signed-out") {
    return <AppShell><h1 className="text-3xl font-semibold">Your profile</h1><SignIn failed={query["sign-in"] === "failed"} /></AppShell>;
  }
  if (profiles.status !== "ok") return <Problem title="Your profile" status={profiles.status} />;
  return (
    <AppShell>
      <div className="flex max-w-3xl flex-wrap items-center justify-between gap-4">
        <h1 className="text-3xl font-semibold">Birth profiles</h1>
        <form action="/auth/signout" method="post"><button className={secondary}>Sign out</button></form>
      </div>
      {query.reading === "failed" && (
        <p role="alert" className="mt-6 max-w-3xl rounded-xl bg-amber-50 p-4 text-sm text-amber-950">The details are saved, but the reading could not be prepared. Please try it again below.</p>
      )}
      {profiles.data.length === 0 && <p className="mt-4 max-w-xl text-sm leading-6 text-slate-600">Add a date, time and place of birth to see a first reading.</p>}
      <ul className="mt-6 max-w-3xl space-y-4">
        {profiles.data.map((p) => (
          <li key={p.id} className="rounded-2xl border bg-white p-6">
            <p className="text-xs font-medium text-amber-800">{WHOSE[p.relationship ?? "other"]}</p>
            <h2 className="mt-1 break-words text-lg font-semibold">{p.display_name}</h2>
            <p className="mt-1 text-sm text-slate-600">{birthText(p)}</p>
            <ProfileActions id={p.id} name={p.display_name} />
          </li>
        ))}
      </ul>
      <Link href="/profile/new" className={`${primary} mt-6`}>Add birth details</Link>
    </AppShell>
  );
}
