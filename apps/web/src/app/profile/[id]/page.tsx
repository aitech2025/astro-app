import { AppShell } from "@/components/app-shell";
import { BirthForm } from "@/components/birth-form";
import { Problem } from "@/components/notices";
import { PageTitle } from "@/components/ui";
import { read } from "@/lib/api";
import type { BirthProfile } from "@/lib/types";
import { latestBirthDate } from "@/lib/words";

export default async function EditProfile({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const profiles = await read<BirthProfile[]>("birth-profiles");
  if (profiles.status !== "ok") return <Problem title="Edit birth details" status={profiles.status} />;
  const profile = profiles.data.find((p) => p.id === id);
  if (!profile) return <Problem title="Edit birth details" status="missing" />;
  return (
    <AppShell>
      <PageTitle title="Edit birth details">Earlier readings stay as they were. Saving makes a new one.</PageTitle>
      <BirthForm profile={profile} latestBirthDate={latestBirthDate()}
        hasOwnProfile={profiles.data.some((p) => p.relationship === "self" && p.id !== id) && profile.relationship !== "self"} />
    </AppShell>
  );
}
