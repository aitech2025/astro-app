/** Send a change or a search from the page. Errors come back as a sentence to show. */
export async function send<T>(method: "GET" | "POST" | "PATCH" | "DELETE", path: string, body?: unknown): Promise<{ data: T } | { error: string }> {
  try {
    const reply = await fetch(`/api/astro/${path}`, {
      method, headers: { "Content-Type": "application/json" }, body: body === undefined ? undefined : JSON.stringify(body),
    });
    if (reply.status === 204) return { data: undefined as T };
    const data = await reply.json();
    if (reply.ok) return { data };
    if (reply.status === 401) return { error: "Your sign-in has ended. Please sign in again." };
    return { error: typeof data.detail === "string" ? data.detail : "Please check the details and try again." };
  } catch {
    return { error: "Astro is not reachable right now. Please try again." };
  }
}
