import "server-only";
import { sessionToken } from "./session";

/** On Vercel, ASTRO_API_ORIGIN is the private address of the API in the same deployment. */
export const apiUrl = () => process.env.ASTRO_API_ORIGIN
  ? new URL("/api/v1", process.env.ASTRO_API_ORIGIN).href
  : process.env.ASTRO_API_URL ?? "http://localhost:8000/api/v1";

export type ApiResult<T> = { status: "ok"; data: T } | { status: "signed-out" | "missing" | "error" };

/** Read from the API as the signed-in person. */
export async function read<T>(path: string): Promise<ApiResult<T>> {
  const token = await sessionToken();
  if (!token) return { status: "signed-out" };
  try {
    const reply = await fetch(`${apiUrl()}/${path}`, { headers: { Authorization: `Bearer ${token}` }, cache: "no-store" });
    if (reply.ok) return { status: "ok", data: await reply.json() };
    if (reply.status === 401) return { status: "signed-out" };
    return { status: reply.status === 404 || reply.status === 422 ? "missing" : "error" };
  } catch {
    return { status: "error" };
  }
}
