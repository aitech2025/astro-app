/** A date and time tried on the home page, carried to the birth details form in this tab only. Never put in an address, where servers would log it. */
export type Moment = { date: string; time: string };
const KEY = "astro.moment";

export function keepMoment(moment: Moment) { try { sessionStorage.setItem(KEY, JSON.stringify(moment)); } catch { /* The form simply starts empty. */ } }
export function forgetMoment() { try { sessionStorage.removeItem(KEY); } catch { /* Nothing was kept. */ } }
export function keptMoment(): Moment | null {
  try {
    const { date, time } = JSON.parse(sessionStorage.getItem(KEY) ?? "null") ?? {};
    return { date: typeof date === "string" ? date : "", time: typeof time === "string" ? time : "" };
  } catch { return null; }
}
