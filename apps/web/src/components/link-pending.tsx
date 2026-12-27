"use client";
import { useLinkStatus } from "next/link";

/** Put inside a <Link>. Shows a small turning sun when the next page takes a moment. */
export function LinkPending({ className = "" }: { className?: string }) {
  const { pending } = useLinkStatus();
  return (
    <span aria-hidden className={`pointer-events-none absolute h-4 w-4 transition-opacity ${pending ? "opacity-100 delay-150" : "opacity-0"} ${className}`}>
      <span className="turning block h-full w-full" style={{ animationDuration: ".9s", animationPlayState: pending ? "running" : "paused" }}><span className="mx-auto block h-1.5 w-1.5 rounded-full bg-gold ring-1 ring-ink" /></span>
    </span>
  );
}
