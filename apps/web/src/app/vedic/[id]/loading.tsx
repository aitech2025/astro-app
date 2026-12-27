import { AppShell } from "@/components/app-shell";

/** Also keeps this long page in one piece: without it, the browser could start working on a half-received page. */
export default function Loading() {
  return <AppShell><h1 className="text-3xl font-semibold">Vedic profile</h1><p role="status" className="mt-6 text-sm text-slate-600">Preparing the charts…</p></AppShell>;
}
