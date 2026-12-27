import "server-only";
import type { NextRequest } from "next/server";
import { webUrl } from "./oidc";

/** Browsers send Origin with every change, so another site cannot act as the signed-in person. */
export const fromThisSite = (request: NextRequest) => request.headers.get("origin") === webUrl().origin;
