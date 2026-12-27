import { AppShell } from "@/components/app-shell";
import { BirthForm } from "@/components/birth-form";
import { Problem } from "@/components/notices";
import { read } from "@/lib/api";
import type { BirthProfile } from "@/lib/types";
import { latestBirthDate } from "@/lib/words";

export default async function NewProfile() {
  const profiles = await read<BirthProfile[]>("birth-profiles");
  if (profiles.status !== "ok") return <Problem title="Add birth details" status={profiles.status} />;
  return (
    <AppShell>
      <h1 className="text-3xl font-semibold">Add birth details</h1>
      <p className="mt-3 max-w-xl text-sm leading-6 text-slate-600">The date, time and place of birth decide where the planets were.</p>
      <BirthForm latestBirthDate={latestBirthDate()} hasOwnProfile={profiles.data.some((p) => p.relationship === "self")} />
    </AppShell>
  );
}
