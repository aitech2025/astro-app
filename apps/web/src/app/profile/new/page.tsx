import { AppShell } from "@/components/app-shell";
import { BirthForm } from "@/components/birth-form";
import { Problem } from "@/components/notices";
import { PageTitle } from "@/components/ui";
import { read } from "@/lib/api";
import type { BirthProfile } from "@/lib/types";
import { latestBirthDate } from "@/lib/words";

export default async function NewProfile() {
  const profiles = await read<BirthProfile[]>("birth-profiles");
  if (profiles.status !== "ok") return <Problem title="Add birth details" status={profiles.status} />;
  return (
    <AppShell>
      <PageTitle title="Add birth details">The date, time and place of birth decide where the planets were.</PageTitle>
      <BirthForm latestBirthDate={latestBirthDate()} hasOwnProfile={profiles.data.some((p) => p.relationship === "self")} />
    </AppShell>
  );
}
