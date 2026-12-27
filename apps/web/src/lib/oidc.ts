import "server-only";
import * as client from "openid-client";

export const webUrl = () => new URL(process.env.ASTRO_WEB_URL ?? "http://localhost:3000");
export const callbackUrl = () => new URL("/auth/callback", webUrl());
export const signInReady = () => Boolean(process.env.ASTRO_AUTH_ISSUER && process.env.ASTRO_AUTH_CLIENT_ID);

export async function provider(): Promise<client.Configuration> {
  const issuer = new URL(process.env.ASTRO_AUTH_ISSUER!);
  // Plain HTTP is only for a provider running on this machine.
  const local = issuer.protocol === "http:" && ["localhost", "127.0.0.1"].includes(issuer.hostname);
  return client.discovery(issuer, process.env.ASTRO_AUTH_CLIENT_ID!, process.env.ASTRO_AUTH_CLIENT_SECRET || undefined,
    undefined, local ? { execute: [client.allowInsecureRequests] } : undefined);
}
