import * as client from "openid-client";
import { NextResponse, type NextRequest } from "next/server";
import { callbackUrl, provider, webUrl } from "@/lib/oidc";
import { SESSION, SIGN_IN, cookieOptions } from "@/lib/session";

export async function GET(request: NextRequest) {
  try {
    const { verifier, state, nonce } = JSON.parse(request.cookies.get(SIGN_IN)!.value);
    // Rebuilt from the configured address, because a hosting proxy can change the one in the request.
    const current = callbackUrl();
    current.search = request.nextUrl.search;
    const tokens = await client.authorizationCodeGrant(await provider(), current, {
      pkceCodeVerifier: verifier, expectedState: state, expectedNonce: nonce, idTokenExpected: true,
    });
    const reply = NextResponse.redirect(new URL("/profile", webUrl()));
    const secondsLeft = tokens.claims()!.exp - Math.floor(Date.now() / 1000);
    reply.cookies.set(SESSION, tokens.id_token!, cookieOptions(secondsLeft));
    reply.cookies.delete(SIGN_IN);
    return reply;
  } catch {
    const reply = NextResponse.redirect(new URL("/profile?sign-in=failed", webUrl()));
    reply.cookies.delete(SIGN_IN);
    return reply;
  }
}
