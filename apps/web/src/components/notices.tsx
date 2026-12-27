import { AppShell } from "./app-shell";
import { Card, Note, PageTitle, primary, secondary } from "./ui";
import { signInReady } from "@/lib/oidc";
import type { ApiResult } from "@/lib/api";

export { primary, secondary };

export function SignIn({ failed = false }: { failed?: boolean }) {
  return (
    <Card className="max-w-xl">
      {failed && <Note tone="care" alert className="mb-5">Sign-in did not finish. Please try again.</Note>}
      <h2 className="heading text-2xl">Sign in to continue</h2>
      <p className="mt-2 text-ink-soft">Your birth details and readings are saved to your own account.</p>
      {signInReady()
        ? <a href="/auth/signin" className={`${primary} mt-6`}>Sign in</a>
        : <Note className="mt-6">Sign-in is not set up yet.</Note>}
    </Card>
  );
}

/** The page to show when the API did not return data. */
export function Problem({ title, status }: { title: string; status: Exclude<ApiResult<never>["status"], "ok"> }) {
  return (
    <AppShell>
      <PageTitle title={title} />
      {status === "signed-out" ? <SignIn /> : (
        <Card className="max-w-xl">{status === "missing" ? "We could not find this. It may have been deleted." : "Astro is not reachable right now. Please try again in a moment."}</Card>
      )}
    </AppShell>
  );
}
