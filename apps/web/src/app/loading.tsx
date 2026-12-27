import { AppShell } from "@/components/app-shell";

export default function Loading() {
  return (
    <AppShell>
      <div role="status" className="grid min-h-[50vh] place-items-center" style={{ animationDelay: "200ms" }}>
        <div className="text-center">
          <svg viewBox="0 0 80 80" width="80" height="80" aria-hidden className="mx-auto">
            <circle cx="40" cy="40" r="30" fill="#C9E2EC" /><path d="M10 40a30 30 0 0 0 60 0Z" fill="#0E2230" />
            <g className="turning" style={{ transformOrigin: "40px 40px", animationDuration: "2.4s" }}><circle cx="40" cy="10" r="8" fill="#F7AB0A" /></g>
          </svg>
          <p className="mt-4 text-ink-soft">Opening the page</p>
        </div>
      </div>
    </AppShell>
  );
}
