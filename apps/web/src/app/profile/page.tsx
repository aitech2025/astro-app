import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { MomentDial } from "@/components/moment-dial";
import { Problem, SignIn } from "@/components/notices";
import { ProfileActions } from "@/components/profile-actions";
import { Card, Note, PageTitle, primary, secondary } from "@/components/ui";
import { read } from "@/lib/api";
import type { BirthProfile } from "@/lib/types";
import { birthText } from "@/lib/words";

const WHOSE: Record<string, string> = { self: "You", family: "Family", friend: "Friend", other: "Someone else" };

export default async function Profile({ searchParams }: { searchParams: Promise<Record<string, string | undefined>> }) {
  const query = await searchParams;
  const profiles = await read<BirthProfile[]>("birth-profiles");
  if (profiles.status === "signed-out") {
    return <AppShell><PageTitle title="Your profile" /><SignIn failed={query["sign-in"] === "failed"} /></AppShell>;
  }
  if (profiles.status !== "ok") return <Problem title="Your profile" status={profiles.status} />;
  const empty = profiles.data.length === 0;
  return (
    <AppShell>
      <PageTitle title="Birth profiles" aside={<form action="/auth/signout" method="post"><button className={secondary}>Sign out</button></form>} />
      {query.reading === "failed" && <Note alert className="mb-6 max-w-3xl">The details are saved, but the reading could not be prepared. Please try it again below.</Note>}
      {empty ? (
        <Card className="max-w-xl"><p>Add a date, time and place of birth to see a first reading.</p><Link href="/profile/new" className={`${primary} mt-6`}>Add birth details</Link></Card>
      ) : (
        <>
          <ul className="stagger grid gap-5 lg:grid-cols-2">
            {profiles.data.map((p, i) => (
              <li key={p.id} style={{ "--i": i } as React.CSSProperties} className="rounded-card bg-white p-5 sm:p-7">
                <div className="flex items-center gap-5">
                  <MomentDial small date={p.birth_date} time={p.local_birth_time ?? ""} precision={p.time_precision} margin={p.time_uncertainty_minutes ?? 0} className="w-24 shrink-0 rounded-full bg-canvas p-1 sm:w-28" />
                  <div className="min-w-0">
                    <p className="font-medium text-gold-deep">{WHOSE[p.relationship ?? "other"]}</p>
                    <h2 className="heading break-words text-2xl">{p.display_name}</h2>
                    <p className="mt-1 leading-6 text-ink-soft">{birthText(p)}</p>
                  </div>
                </div>
                <ProfileActions id={p.id} name={p.display_name} />
              </li>
            ))}
          </ul>
          <Link href="/profile/new" className={`${primary} mt-7`}>Add birth details</Link>
        </>
      )}
    </AppShell>
  );
}
