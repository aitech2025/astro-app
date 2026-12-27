import { NextResponse, type NextRequest } from "next/server";
import { webUrl } from "@/lib/oidc";
import { fromThisSite } from "@/lib/same-origin";
import { SESSION } from "@/lib/session";

export async function POST(request: NextRequest) {
  if (!fromThisSite(request)) return new NextResponse(null, { status: 403 });
  const reply = NextResponse.redirect(new URL("/", webUrl()), 303);
  reply.cookies.delete(SESSION);
  return reply;
}
