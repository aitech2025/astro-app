import { AppShell } from "@/components/app-shell";
import { MomentDial } from "@/components/moment-dial";
import { Card, PageTitle, Pill } from "@/components/ui";

export default function Compatibility() {
  return (
    <AppShell>
      <PageTitle title="Compatibility" aside={<Pill tone="mixed">Not ready yet</Pill>}>Two birth moments, read side by side, to explore how two people understand each other.</PageTitle>
      <Card>
        <div className="mx-auto grid max-w-2xl grid-cols-2 gap-4 py-2 sm:gap-10" aria-hidden>
          <MomentDial small date="1992-03-14" time="07:20" className="w-full rounded-full bg-canvas p-1.5" />
          <MomentDial small date="1990-10-02" time="21:45" className="w-full rounded-full bg-canvas p-1.5" />
        </div>
        <p className="mx-auto mt-6 max-w-xl text-center text-ink-soft">Astro will ask for the other person&apos;s consent first, and it will not tell you whether a relationship will last.</p>
      </Card>
    </AppShell>
  );
}
