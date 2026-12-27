import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Card, PageTitle, Pill, primary } from "@/components/ui";

const QUESTIONS = ["What should I focus on this month?", "What themes are active in my career?", "What does my chart say about relationships?"];

export default function Ask() {
  return (
    <AppShell>
      <PageTitle title="Ask Astro" aside={<Pill tone="mixed">Not ready yet</Pill>}>Soon you will be able to ask a question in your own words. These are the kinds it will take.</PageTitle>
      <ul className="stagger">
        {QUESTIONS.map((q, i) => <li key={q} style={{ "--i": i + 1 } as React.CSSProperties} className="heading border-t border-line py-6 text-[clamp(1.35rem,1rem+1.8vw,2.1rem)]">{q}</li>)}
      </ul>
      <Card className="mt-4 flex flex-wrap items-center justify-between gap-5">
        <p className="max-w-lg">Until then, a reading covers career and money.</p>
        <Link href="/profile" className={primary}>Go to birth profiles</Link>
      </Card>
    </AppShell>
  );
}
