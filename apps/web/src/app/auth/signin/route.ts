import * as client from "openid-client";
import { NextResponse } from "next/server";
import { callbackUrl, provider, signInReady, webUrl } from "@/lib/oidc";
import { SIGN_IN, cookieOptions } from "@/lib/session";

export async function GET() {
  if (!signInReady()) return NextResponse.redirect(new URL("/profile", webUrl()));
  const verifier = client.randomPKCECodeVerifier();
  const state = client.randomState();
  const nonce = client.randomNonce();
  let target: URL;
  try {
    target = client.buildAuthorizationUrl(await provider(), {
      redirect_uri: callbackUrl().href, scope: "openid email profile", state, nonce,
      code_challenge: await client.calculatePKCECodeChallenge(verifier), code_challenge_method: "S256",
    });
  } catch {
    return NextResponse.redirect(new URL("/profile?sign-in=failed", webUrl()));
  }
  const reply = NextResponse.redirect(target);
  reply.cookies.set(SIGN_IN, JSON.stringify({ verifier, state, nonce }), cookieOptions(600));
  return reply;
}
