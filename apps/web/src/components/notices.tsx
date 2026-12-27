import { AppShell } from "./app-shell";
import { signInReady } from "@/lib/oidc";
import type { ApiResult } from "@/lib/api";

export const primary = "inline-flex items-center justify-center rounded-full bg-midnight px-5 py-3 text-sm font-semibold text-white disabled:opacity-60";
export const secondary = "inline-flex items-center justify-center rounded-full border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 disabled:opacity-60";

export function SignIn({ failed = false }: { failed?: boolean }) {
  return (
    <div className="mt-8 max-w-xl rounded-2xl border bg-white p-6">
      {failed && <p role="alert" className="mb-4 rounded-xl bg-red-50 p-3 text-sm text-red-800">Sign-in did not finish. Please try again.</p>}
      <h2 className="font-semibold">Sign in to continue</h2>
      <p className="mt-2 text-sm leading-6 text-slate-600">Your birth details and readings are saved to your own account.</p>
      {signInReady()
        ? <a href="/auth/signin" className={`${primary} mt-5`}>Sign in</a>
        : <p className="mt-5 rounded-xl bg-amber-50 p-3 text-sm text-amber-950">Sign-in is not set up yet.</p>}
    </div>
  );
}

/** The page to show when the API did not return data. */
export function Problem({ title, status }: { title: string; status: Exclude<ApiResult<never>["status"], "ok"> }) {
  return (
    <AppShell>
      <h1 className="text-3xl font-semibold">{title}</h1>
      {status === "signed-out" ? <SignIn /> : (
        <p className="mt-6 max-w-xl rounded-2xl border bg-white p-6 text-sm text-slate-600">
          {status === "missing" ? "We could not find this. It may have been deleted." : "Astro is not reachable right now. Please try again in a moment."}
        </p>
      )}
    </AppShell>
  );
}
