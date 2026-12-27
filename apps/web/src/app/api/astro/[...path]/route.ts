import { NextResponse, type NextRequest } from "next/server";
import { apiUrl } from "@/lib/api";
import { fromThisSite } from "@/lib/same-origin";
import { sessionToken } from "@/lib/session";

const ALLOWED = new Set(["places", "birth-profiles", "readings", "vedic-profiles"]);

/** Passes a browser request to the API with the person's token, which the page itself never sees. */
async function forward(request: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
  const { path } = await params;
  if (!ALLOWED.has(path[0]) || path.some((part) => part === "." || part === "..")) {
    return NextResponse.json({ detail: "Not found." }, { status: 404 });
  }
  if (request.method !== "GET" && !fromThisSite(request)) {
    return NextResponse.json({ detail: "This request came from another site." }, { status: 403 });
  }
  const token = await sessionToken();
  if (!token) return NextResponse.json({ detail: "Sign in is required." }, { status: 401 });
  try {
    const reply = await fetch(`${apiUrl()}/${path.map(encodeURIComponent).join("/")}${request.nextUrl.search}`, {
      method: request.method,
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: request.method === "GET" ? undefined : (await request.text()) || undefined,
      cache: "no-store",
    });
    const body = reply.status === 204 ? null : await reply.text();
    return new NextResponse(body, { status: reply.status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json({ detail: "Astro is not reachable right now. Please try again." }, { status: 502 });
  }
}

export { forward as GET, forward as POST, forward as PATCH, forward as DELETE };
