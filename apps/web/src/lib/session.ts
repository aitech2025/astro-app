import "server-only";
import { cookies } from "next/headers";
import { webUrl } from "./oidc";

export const SESSION = "astro_session";
export const SIGN_IN = "astro_sign_in";

/** Scripts in the page cannot read these cookies, and other sites cannot send them with a change. */
export const cookieOptions = (maxAge: number) =>
  ({ httpOnly: true, sameSite: "lax", secure: webUrl().protocol === "https:", path: "/", maxAge }) as const;

export async function sessionToken(): Promise<string | undefined> {
  return (await cookies()).get(SESSION)?.value;
}
