"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { send } from "@/lib/send";
import type { Reading } from "@/lib/types";
import type { VedicProfile } from "@/lib/vedic";

const button = "inline-flex items-center rounded-full border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 disabled:opacity-60";

export function ProfileActions({ id, name }: { id: string; name: string }) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState("");

  async function run(action: () => Promise<{ error: string } | { data: unknown }>, then: (data: unknown) => void) {
    setBusy(true);
    setError("");
    const reply = await action();
    if ("error" in reply) setError(reply.error);
    else then(reply.data);
    setBusy(false);
  }

  if (confirming) {
    return (
      <div role="alertdialog" aria-label={`Delete ${name}`} className="mt-4 rounded-xl bg-red-50 p-4 text-sm text-red-900">
        <p>Delete {name}&apos;s birth details, Vedic profile and all their readings? This cannot be undone.</p>
        <div className="mt-3 flex flex-wrap gap-2">
          <button disabled={busy} className="rounded-full bg-red-800 px-4 py-2 font-medium text-white disabled:opacity-60"
            onClick={() => run(() => send("DELETE", `birth-profiles/${id}`), () => router.refresh())}>Delete</button>
          <button autoFocus disabled={busy} className={button} onClick={() => setConfirming(false)}>Keep</button>
        </div>
        {error && <p role="alert" className="mt-3">{error}</p>}
      </div>
    );
  }
  return (
    <div className="mt-4">
      <div className="flex flex-wrap gap-2">
        <button disabled={busy} className="rounded-full bg-midnight px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
          onClick={() => run(() => send<Reading>("POST", `birth-profiles/${id}/readings`), (reading) => router.push(`/readings/${(reading as Reading).id}`))}>
          {busy ? "Preparing…" : "Today's reading"}
        </button>
        <button disabled={busy} className={button}
          onClick={() => run(() => send<VedicProfile>("POST", `birth-profiles/${id}/vedic-profile`), (saved) => router.push(`/vedic/${(saved as VedicProfile).id}`))}>
          Vedic profile and charts
        </button>
        <Link className={button} href={`/profile/${id}`}>Edit</Link>
        <button disabled={busy} className={button} onClick={() => setConfirming(true)}>Delete</button>
      </div>
      {error && <p role="alert" className="mt-3 text-sm text-red-800">{error}</p>}
    </div>
  );
}
