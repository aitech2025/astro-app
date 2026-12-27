import type { ReactNode } from "react";
import { Fact, More, Pairs, Section, Table } from "@/components/vedic/blocks";
import { DashaTree } from "@/components/vedic/dasha-tree";
import { KundliCharts } from "@/components/vedic/kundli";
import { Now } from "@/components/vedic/now";
import { YearCharts } from "@/components/vedic/year-chart";
import { SIGNS, type Kundli as Drawing } from "@/lib/kundli";
import type { Dasha, ListedPeriod, Transits, VedicPlanet, VedicProfile, VedicResult, YearChart } from "@/lib/vedic";
import { dateText, spanText } from "@/lib/words";

type Props = { profile: VedicProfile };
const UNSETTLED = "Depends on birth time";

/** Any stored value as text. Empty means the birth time does not settle it. */
function show(value: unknown, empty = "–"): string {
  if (value === null || value === undefined) return empty;
  if (Array.isArray(value)) return value.length ? value.map((v) => show(v)).join(", ") : "None";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (typeof value === "number") return Number.isInteger(value) ? String(value) : value.toFixed(2);
  return String(value);
}
const plain = (key: string) => { const text = key.replaceAll("_", " "); return text[0].toUpperCase() + text.slice(1); };
const today = () => new Date().toISOString().slice(0, 10);
const Note = ({ children }: { children: ReactNode }) => <p className="max-w-3xl text-ink-soft">{children}</p>;
const Heading = ({ children }: { children: ReactNode }) => <h3 className="heading mt-8 text-lg">{children}</h3>;
const degrees = (p: { degree: number | null; minute: number | null; second: number | null }) =>
  p.degree === null ? "–" : `${p.degree}° ${String(p.minute).padStart(2, "0")}′ ${String(p.second).padStart(2, "0")}″`;
const star = (p: { nakshatra: string | null; nakshatra_pada: number | null }) => p.nakshatra ? `${p.nakshatra} ${p.nakshatra_pada ?? ""}`.trim() : "–";

/** The settled value, or the few it could be. */
function possible(r: VedicResult, path: string, value: unknown): string {
  if (value !== null && value !== undefined) return show(value);
  const options = r.reliability.depends_on_birth_time[path];
  return options && options.length <= 3 ? options.map((o) => show(o)).join(" or ") : UNSETTLED;
}

const lagna = (r: VedicResult): Drawing => ({ title: "Birth chart", note: "Lagna, D1", first: r.ascendant.sign, planets: r.planets });
function varga(r: VedicResult, id: string, title?: string): Drawing {
  const c = r.divisional_charts.find((v) => v.chart === id)!;
  return { title: title ?? `${c.chart} ${c.name}`, note: title ? `${c.chart}` : c.association, first: c.ascendant.sign,
    planets: c.planets.map((p) => ({ ...p, retrograde: r.planets.find((q) => q.name === p.name)?.retrograde })) };
}
const from = (r: VedicResult, name: "Moon" | "Sun"): Drawing | null => {
  const sign = r.planets.find((p) => p.name === name)!.sign;
  return !sign ? null : { title: `${name} chart`, note: `Houses counted from the ${name}`, first: sign, planets: r.planets };
};
function chalit(r: VedicResult): Drawing | null {
  const houses = r.bhava_chalit.map((h) => h.middle === null || h.planets === null ? null : { sign: SIGNS[Math.floor(h.middle / 30) % 12], planets: h.planets });
  return houses.some((h) => h === null) ? null : { title: "Chalit chart", note: "By exact house edges", first: r.ascendant.sign, planets: r.planets, houses: houses as NonNullable<Drawing["houses"]> };
}

export function Identity({ profile: { result: r, current_periods } }: Props) {
  const i = r.identity, p = r.panchanga, m = p.lunar_month;
  const id = (key: string) => possible(r, `identity.${key}`, i[key]);
  const day = (key: string) => possible(r, `panchanga.${key}`, p[key]);
  const clock = (key: string) => typeof p[key] === "string" ? (p[key] as string).slice(11, 16) : UNSETTLED;
  const sign = (key: string) => i[`${key}_sign`] ? `${i[`${key}_sign`]} (${i[`${key}_sign_sanskrit`]})` : id(`${key}_sign`);
  return (
    <>
      <dl className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Fact term="Moon sign (Janma Rashi)">{sign("moon")}</Fact>
        <Fact term="Rising sign (Lagna)">{sign("ascendant")}</Fact>
        <Fact term="Birth star (Janma Nakshatra)">{id("nakshatra")}{i.nakshatra && i.nakshatra_pada ? `, quarter ${i.nakshatra_pada}` : ""}</Fact>
        <Fact term="Sun sign (Surya Rashi)">{sign("sun")}</Fact>
      </dl>
      {current_periods.length > 0 && (
        <Section title="Running now"><RunningNow periods={current_periods} /></Section>
      )}
      <Section title="Birth chart"><KundliCharts large charts={[lagna(r), varga(r, "D9", "Navamsa")]} /></Section>
      <Section title="Signs and star">
        <Pairs rows={[
          ["Moon sign lord", id("moon_sign_lord")], ["Rising sign lord", id("ascendant_sign_lord")], ["Star lord", id("nakshatra_lord")],
          ["Star deity", id("nakshatra_deity")], ["Star symbol", id("nakshatra_symbol")], ["Star element", id("nakshatra_element")],
          ["Gana", id("nakshatra_gana")], ["Yoni", id("nakshatra_yoni")], ["Nadi", id("nakshatra_nadi")],
          ["Varna (by Moon sign)", id("moon_sign_varna")], ["Vashya", id("moon_sign_vashya")],
          ["Moon sign element", id("moon_sign_element")], ["Moon sign nature", id("moon_sign_modality")],
          ["Rising sign element", id("ascendant_sign_element")], ["Rising sign nature", id("ascendant_sign_modality")]]} />
      </Section>
      <Section title="Panchanga at birth">
        <Pairs rows={[
          ["Tithi", p.tithi ? `${p.paksha} ${p.tithi}` : day("tithi")], ["Weekday", p.vara ? `${p.vara_english} (${p.vara})` : day("vara_english")],
          ["Yoga", day("nitya_yoga")], ["Karana", day("karana")], ["Sunrise", clock("sunrise")], ["Sunset", clock("sunset")], ["Born by", day("born_by")],
          ["Lunar month (Amanta)", show(m.amanta, UNSETTLED)], ["Lunar month (Purnimanta)", show(m.purnimanta, UNSETTLED)],
          ["Shaka year", show(m.shaka_year, UNSETTLED)], ["Vikrama year", show(m.vikrama_year, UNSETTLED)], ["Samvatsara", show(m.samvatsara, UNSETTLED)],
          ["Season", m.ritu ? `${m.ritu_english} (${m.ritu})` : UNSETTLED], ["Ayana", day("ayana")]]} />
      </Section>
    </>
  );
}

/** The nested periods, longest first. The bar shows how much of each has passed by today. */
function RunningNow({ periods }: { periods: VedicProfile["current_periods"] }) {
  const now = Date.now();
  return (
    <ul>{periods.map((c) => {
      const from = Date.parse(c.start ?? ""), to = Date.parse(c.end ?? "");
      return (
        <li key={c.level} className="grid gap-x-6 border-t border-line py-3 sm:grid-cols-[1fr_1fr_1.4fr] sm:items-center">
          <span className="text-ink-soft">{c.level}</span><span className="heading text-lg">{c.planet}</span>
          <span className="tabular-nums">{spanText(c)}
            {to > from && <span aria-hidden className="mt-1.5 block h-2 overflow-hidden rounded-full bg-canvas"><span className="grow-x block h-full rounded-full bg-gold" style={{ width: `${Math.min(100, Math.max(0, (now - from) / (to - from) * 100)).toFixed(1)}%` }} /></span>}</span>
        </li>
      );
    })}</ul>
  );
}

export function Kundli({ profile: { result: r } }: Props) {
  const main = [lagna(r), from(r, "Moon"), varga(r, "D9", "Navamsa"), from(r, "Sun"), chalit(r)].filter((c) => c !== null);
  const known = r.ascendant.sign !== null;
  return (
    <>
      <Section title="Main charts"><KundliCharts large charts={main} /></Section>
      <Section title="Planet positions">
        <Table label="Planet positions" head={["Planet", "Sign", "Degrees", "Star and quarter", "House"]} rows={[
          ["Rising point", possible(r, "identity.ascendant_sign", r.ascendant.sign), degrees(r.ascendant), star(r.ascendant), known ? 1 : "–"],
          ...r.planets.map((p) => [planetName(p), possible(r, `planets.${p.name}.sign`, p.sign), degrees(p), star(p), show(p.house)])]} />
      </Section>
      <Section title="Divisional charts">
        <div className="mb-4"><Note>Each splits a sign into smaller parts for one area of life. The higher the number, the more exact the birth time must be.</Note></div>
        <KundliCharts charts={r.divisional_charts.filter((c) => c.chart !== "D1").map((c) => varga(r, c.chart))} />
      </Section>
      <Section title="Houses">
        {known ? <>
          <Table label="Houses" head={["House", "About", "Sign", "Lord", "Lord sits in", "Planets", "Aspected by"]} rows={r.houses.map((h) => [
            `${h.house}. ${h.name}`, h.significations, show(h.sign), show(h.lord), show(h.lord_in_house), show(h.planets), show(h.aspecting_planets)])} />
          <More title="Exact house edges (Chalit)"><Table label="Chalit house edges" head={["House", "Starts", "Middle", "Ends", "Planets"]} rows={r.bhava_chalit.map((h) => [
            h.house, place(h.start), place(h.middle), place(h.end), show(h.planets)])} /></More>
        </> : <Note>Houses need a more exact birth time.</Note>}
      </Section>
    </>
  );
}
const place = (x: number | null) => x === null ? "–" : `${SIGNS[Math.floor(x / 30) % 12]} ${(Math.floor((x % 30) * 100) / 100).toFixed(2)}°`;
const planetName = (p: VedicPlanet) => p.name + (p.retrograde && p.name !== "Rahu" && p.name !== "Ketu" ? " (retrograde)" : "");

function PeriodList({ dasha, name }: { dasha: Dasha; name: (p: ListedPeriod) => string }) {
  if (!dasha.available || !dasha.periods) return <Note>These need a more exact birth time.</Note>;
  const now = today();
  return (
    <ul>{dasha.periods.map((p) => {
      const line = <span className="inline-flex w-[calc(100%-1.5rem)] flex-wrap justify-between gap-x-4 align-top"><span className="font-semibold">{name(p)}{p.start <= now && now < p.end && <Now />}</span><span className="text-ink-soft">{spanText(p)}</span></span>;
      return (
        <li key={p.start} className="border-t border-line py-2.5">
          {p.sub_periods ? <details className="group"><summary className="cursor-pointer">{line}</summary><ul className="mt-2 border-l-2 border-gold pl-3">{p.sub_periods.map((s) => (
            <li key={s.start} className="flex flex-wrap justify-between gap-x-4 py-1"><span>{name(s)}{s.start <= now && now < s.end && <Now />}</span><span className="text-ink-soft">{spanText(s)}</span></li>))}</ul></details> : line}
        </li>
      );
    })}</ul>
  );
}

export function Dashas({ profile: { id, result: r } }: Props) {
  const v = r.dashas.vimshottari, s = r.saturn_periods, now = today();
  return (
    <>
      <Section title="Vimshottari Dasha">
        {v.available && v.periods ? <>
          <Note>
            {v.balance && `At birth, ${v.balance.years} years, ${v.balance.months} months and ${v.balance.days} days of the ${v.first_lord} period were left. `}
            Open a period to see the ones inside it, five levels deep.
            {!!v.date_uncertainty_days && ` Dates could move by up to ${v.date_uncertainty_days} days, because the birth time is not exact.`}
          </Note>
          <div className="mt-3"><DashaTree profileId={id} periods={v.periods as { planet: string; start: string; end: string }[]} now={now} /></div>
        </> : <Note>These dates need a more exact birth time.{v.possible_first_lords && ` The first period could be ${v.possible_first_lords.join(" or ")}.`}</Note>}
      </Section>
      {s && (
        <Section title="Sade Sati and Small Panoti">
          <Note>The times Saturn passes over and near the Moon sign. Tradition treats them as demanding, but they are not a prediction.</Note>
          {s.periods ? <>
            <Table label="Sade Sati and Small Panoti" head={["Period", "Dates", "Saturn in"]} rows={s.periods.map((p) => [
              <span key="k">{p.kind}{p.phase && `, ${p.phase.toLowerCase()}`}{p.start <= now && (!p.end || now < p.end) && <Now />}</span>, p.end ? spanText(p) : `from ${dateText(p.start)}`, p.saturn_sign])} />
            <p className="mt-4 text-ink-soft">Listed up to {dateText(s.until)}, the last date the planet data covers.</p>
          </> : <div className="mt-3"><Note>The birth time decides the Moon sign on this day, so these cannot be listed.</Note></div>}
        </Section>
      )}
      {r.dashas.yogini && <Section title="Yogini Dasha"><PeriodList dasha={r.dashas.yogini} name={(p) => `${p.yogini} (${p.planet})`} /></Section>}
      <Section title="Chara Dasha"><PeriodList dasha={r.dashas.chara} name={(p) => p.sign!} /></Section>
      <Section title="Ashtottari Dasha">
        {r.dashas.ashtottari.recommended_for_chart === false && <Note>The classical text recommends this for some charts only, and this is not one of them.</Note>}
        <PeriodList dasha={r.dashas.ashtottari} name={(p) => p.planet!} />
      </Section>
    </>
  );
}

export function ThisYear({ profile: { id, result: r }, transits, year }: Props & { transits: Transits | null; year: YearChart | null }) {
  return (
    <>
      <Section title="Where the planets are now">
        {transits ? <>
          <KundliCharts large charts={[{ title: "Today, seen from the birth chart", note: dateText(transits.at), first: r.ascendant.sign, planets: transits.planets }]} />
          <Table label="Planets now" head={["Planet", "Sign", "Star and quarter", "House", "House from Moon", "Ashtakavarga points (of 8)"]} rows={transits.planets.map((p) => [
            p.name + (p.retrograde && p.name !== "Rahu" && p.name !== "Ketu" ? " (retrograde)" : ""), p.sign, star(p), show(p.house), show(p.house_from_moon), show(p.points_of_8)])} />
        </> : <Note>Today&apos;s positions could not be loaded. Please try again in a moment.</Note>}
      </Section>
      <Section title="Yearly chart (Varshaphal)">
        {year ? <YearCharts profileId={id} first={year} timezone={r.birth.timezone} />
          : r.reliability.birth_time === "exact" ? <Note>The yearly chart could not be loaded. Please try again in a moment.</Note>
          : <Note>The yearly chart needs an exact time of birth.</Note>}
      </Section>
    </>
  );
}

const YOGA: Record<string, string> = { present: "Present", cancelled: "Present, but cancelled", depends_on_birth_time: UNSETTLED };

export function Planets({ profile: { result: r } }: Props) {
  const c = r.conditions, points = r.ashtakavarga;
  const having = (test: (p: VedicPlanet) => boolean | null) => show(r.planets.filter(test).map((p) => p.name));
  const pairs = (list: string[][] | null) => list === null ? "–" : list.length ? list.map((p) => p.join(" and ")).join("; ") : "None";
  const found = r.yogas.findings?.filter((y) => y.status in YOGA);
  return (
    <>
      <Section title="Condition of each planet">
        <Table label="Condition of each planet" head={["Planet", "Sign", "Dignity", "Motion", "Too close to the Sun", "Aspects houses", "Aspects planets"]} rows={r.planets.map((p) => [
          p.name, show(p.sign), p.dignity ? plain(p.dignity) : "–", p.motion ? plain(p.motion) : "–", show(p.combust), show(p.aspected_houses), show(p.aspected_planets)])} />
        <div className="mt-5"><Pairs rows={[
          ["Together in a sign", pairs(c.conjunctions)], ["Aspect each other", pairs(c.mutual_aspects)],
          ["Vargottama", having((p) => p.vargottama)], ["Pushkara Navamsa", having((p) => p.pushkara_navamsa)], ["At the edge of a sign", having((p) => p.sandhi)]]} /></div>
      </Section>
      <Section title="Yogas and doshas">
        {!found ? <Note>These appear once an astrologer has approved the rules.</Note> : <>
          <Note>Draft rules, not yet approved by an astrologer. Each is a pattern in the chart, not a prediction.</Note>
          <ul className="mt-3">{found.map((y) => (
            <li key={y.id} className="border-t border-line py-3.5">
              <p className="flex flex-wrap justify-between gap-x-4"><span className="font-semibold">{y.name}</span><span className="text-ink-soft">{YOGA[y.status]}</span></p>
              <p className="text-ink-soft">{y.rule}{!!y.exceptions_met?.length && ` Exception that applies: ${y.exceptions_met.join("; ").replace(/\.$/, "")}.`}</p>
              <p className="text-base text-ink-soft">{y.source}</p>
            </li>))}</ul>
          <p className="mt-4 text-ink-soft">Checked and not present: {r.yogas.findings!.filter((y) => y.status === "absent").map((y) => y.name).join(", ") || "none"}.</p>
        </>}
      </Section>
      <Section title="Planet strength (Shadbala)">
        <Table label="Shadbala" head={["Planet", "Total (rupas)", "Needed", "Position", "Direction", "Time", "Motion", "Natural", "Aspects"]} rows={r.shadbala.map((s) => [
          s.planet, show(s.rupas), show(s.required_rupas), show(s.sthana), show(s.dig), show(s.kala), show(s.cheshta), show(s.naisargika), show(s.drik)])} />
        <p className="mt-4 text-ink-soft">The parts are in sixtieths of a rupa.</p>
        <More title="Other measures and states"><Table label="Other measures" head={["Planet", "Ishta", "Kashta", "Vimshopaka (of 20)", "State by degree", "By sign", "By third", "By condition"]} rows={r.other_strengths.map((o) => [
          o.planet, show(o.ishta_phala), show(o.kashta_phala), show(o.vimshopaka.shodashavarga), show(o.avasthas.by_degree), show(o.avasthas.by_sign), show(o.avasthas.by_third), show(o.avasthas.by_condition)])} /></More>
      </Section>
      {r.bhava_bala && (
        <Section title="House strength (Bhava Bala)">
          {r.ascendant.sign === null ? <Note>This needs a more exact birth time.</Note> :
            <Table label="House strength" head={["House", "Total (rupas)", "Lord", "Direction", "Aspects", "Planets in it", "Rising sign"]} rows={r.bhava_bala.map((b) => [
              b.house, show(b.rupas), show(b.lord), show(b.direction), show(b.aspect), show(b.occupants), show(b.rising)])} />}
        </Section>
      )}
      <Section title="Ashtakavarga">
        <Note>Points each sign receives. Each planet&apos;s row counts up to 8.</Note>
        <Points label="Ashtakavarga" rows={[...Object.entries(points.bhinnashtakavarga), ["Total", points.sarvashtakavarga]]} />
        {points.prastarashtakavarga && <More title="Who gives each point (Prastara)">{Object.entries(points.prastarashtakavarga).map(([planet, given]) => (
          <div key={planet}><Heading>{planet}</Heading><Points label={`Points for ${planet}`} rows={Object.entries(given)} /></div>))}</More>}
      </Section>
      {r.friendships && (
        <Section title="Friendships">
          <Table label="Friendships" head={["Planet", "Great friend", "Friend", "Neutral", "Enemy", "Great enemy", "Unsettled"]} rows={[...new Set(r.friendships.map((f) => f.planet))].map((planet) => [
            planet, ...["great_friend", "friend", "neutral", "enemy", "great_enemy", null].map((kind) =>
              r.friendships!.filter((f) => f.planet === planet && f.combined === kind).map((f) => f.other).join(", ") || "–")])} />
        </Section>
      )}
    </>
  );
}

const Points = ({ label, rows }: { label: string; rows: [string, number[] | null][] }) => (
  <Table label={label} head={["", ...SIGNS.map((s) => s.slice(0, 3))]} rows={rows.map(([name, list]) => [name, ...(list ?? Array<null>(12).fill(null)).map((n) => show(n))])} />
);

export function Advanced({ profile: { result: r } }: Props) {
  const a = r.advanced, kp = r.kp, lal = r.lal_kitab?.findings, lucky = r.traditional.findings;
  const at = (key: string) => { const v = a[key] as { sign?: string | null } | string | string[] | null; return show(v && typeof v === "object" && "sign" in v ? v.sign : v, UNSETTLED); };
  const fixed = new Map((a.sthira_karakas ?? []).map((k) => [k.karaka, k.planet]));
  return (
    <>
      <Section title="Jaimini factors">
        <Table label="Jaimini significators" head={["Significator", "By degree (Chara)", "Fixed (Sthira)"]} rows={a.chara_karakas.map((k) => [k.karaka, show(k.planet, UNSETTLED), show(fixed.get(k.karaka))])} />
        <div className="mt-5"><Pairs rows={["karakamsha", "swamsha", "arudha_lagna", "upapada_lagna", "indu_lagna", "varnada_lagna", "bhava_lagna", "hora_lagna", "ghati_lagna"].map((k) => [plain(k), at(k)])} /></div>
        <More title="Arudha of each house"><Pairs rows={a.arudhas.map((h) => [`House ${h.house}`, show(h.sign, UNSETTLED)])} /></More>
      </Section>
      <Section title="Lords with a special role"><Pairs rows={[["Badhaka", show((a.badhaka as { planet: string | null }).planet, UNSETTLED)], ["Maraka", at("maraka_planets")], ["Yogakaraka", at("yogakaraka_planets")]]} /></Section>
      <Section title="Matching details">
        <Pairs rows={Object.entries(r.compatibility).filter(([k]) => k !== "manglik").map(([k, v]) => [plain(k), show(v, UNSETTLED)])} />
      </Section>
      {kp && (
        <Section title="KP system">
          <Note>A separate system with its own zodiac offset and houses. Its positions differ slightly from the rest of this profile and are never mixed with it.</Note>
          {kp.available ? <>
            <Heading>House cusps</Heading>
            <Table label="KP house cusps" head={["Cusp", "Position", "Sign lord", "Star lord", "Sub lord", "Sub-sub lord"]} rows={kp.cusps!.map((c) => [c.house, place(c.longitude), show(c.sign_lord), show(c.star_lord), show(c.sub_lord), show(c.sub_sub_lord)])} />
            <Heading>Planets</Heading>
            <Table label="KP planets" head={["Planet", "House", "Sign lord", "Star lord", "Sub lord", "Sub-sub lord", "Signifies by star", "Signifies by sub"]} rows={kp.planets!.map((p) => [p.name, show(p.house), show(p.sign_lord), show(p.star_lord), show(p.sub_lord), show(p.sub_sub_lord), show(p.signifies_by_star), show(p.signifies_by_sub)])} />
            <More title="KP life periods"><PeriodList dasha={kp.vimshottari!} name={(p) => p.planet!} /></More>
          </> : <div className="mt-3"><Note>This needs a birth time.</Note></div>}
        </Section>
      )}
      {(r.outer_planets || r.western_aspects) && (
        <Section title="Uranus, Neptune and Pluto, and Western aspects">
          <Note>Not part of classical Vedic astrology. Shown because some printed reports include them.</Note>
          {r.outer_planets && <Table label="Outer planets" head={["Planet", "Sign", "Degrees", "Star and quarter", "House"]} rows={r.outer_planets.map((p) => [p.name + (p.retrograde ? " (retrograde)" : ""), show(p.sign), p.degree === null ? "–" : `${p.degree.toFixed(2)}°`, star(p), show(p.house)])} />}
          {r.western_aspects?.planets && <More title="Aspects between planets"><Aspects list={r.western_aspects.planets} /></More>}
          {r.western_aspects?.houses && <More title="Aspects to house middles"><Aspects list={r.western_aspects.houses} house /></More>}
        </Section>
      )}
      {lucky && (
        <Section title="Traditional associations">
          <Note>Folk associations in draft, not yet reviewed. Nothing here is a reason to buy or avoid anything.</Note>
          <div className="mt-3"><Pairs rows={Object.entries(lucky).filter(([k]) => k !== "withheld" && k !== "unfavourable").map(([k, v]) => [plain(k), show(v, UNSETTLED)])} /></div>
          {lucky.unfavourable && <More title="Held unfavourable for this Moon sign (Ghatak)"><Pairs rows={Object.entries(lucky.unfavourable).map(([k, v]) => [plain(k), show(v)])} /></More>}
        </Section>
      )}
      {lal && (
        <Section title="Lal Kitab">
          <Note>A separate modern system, in draft. It drops the signs and reads houses alone. Its remedies are left out.</Note>
          {r.ascendant.sign !== null && <div className="mt-4"><KundliCharts large charts={[{ title: "Lal Kitab chart", first: "Aries", planets: lal.houses.map((h) => ({ name: h.name, sign: h.house === null ? null : SIGNS[h.house - 1] })) }]} /></div>}
          <More title="35-year periods"><PeriodList dasha={{ available: true, periods: lal.periods }} name={(p) => p.planet!} /></More>
        </Section>
      )}
    </>
  );
}

const Aspects = ({ list, house = false }: { list: { from: string; to: string | number; aspect: string; from_exact: number; strength: number }[]; house?: boolean }) => (
  <Table label="Western aspects" head={["From", "To", "Aspect", "Degrees from exact", "Strength"]} rows={list.map((w) => [w.from, house ? `House ${w.to}` : w.to, w.aspect, w.from_exact.toFixed(2), w.strength.toFixed(2)])} />
);

export function Calculation({ profile: { result: r, created_at } }: Props) {
  const b = r.birth, moved = r.reliability.changes_if_time_is_off_by["5"];
  return (
    <>
      <Section title="Birth details used">
        <Pairs rows={[
          ["Date", dateText(b.date)], ["Time", b.time?.slice(0, 8) ?? "Not known"], ["Birth time is", plain(r.reliability.birth_time)], ["Universal time", b.utc ? b.utc.slice(0, 19).replace("T", " ") : "–"],
          ["Place", b.place.label], ["Latitude and longitude", `${b.latitude.toFixed(4)}, ${b.longitude.toFixed(4)}`], ["Timezone", b.timezone], ["Daylight saving", show(b.daylight_saving)],
          ["Place found in our list", show(b.place.verified)], ["Timezone matches the place", show(b.place.timezone_verified)]]} />
        {moved && <p className="mt-5 max-w-3xl text-ink-soft">If the birth time were wrong by five minutes, this would change: {moved.map((m) => m.replace("divisional_charts.", "").replaceAll(".", " ").replaceAll("_", " ")).join(", ") || "none of the main facts"}.</p>}
      </Section>
      <Section title="Method">
        <Pairs rows={[...Object.entries(r.settings).map(([k, v]): [string, ReactNode] => [plain(k), show(v)]),
          ["Engine", r.versions.engine], ["Planet data", r.versions.ephemeris], ["Timezone data", r.versions.timezone_data], ["Rules", `${r.versions.knowledge_release.id} ${r.versions.knowledge_release.version}`],
          ["Calculated on", dateText(created_at)], ["Result fingerprint", r.output_hash.slice(0, 16)]]} />
      </Section>
      {r.astronomy && <Section title="Figures behind the chart"><Pairs rows={Object.entries(r.astronomy).map(([k, v]) => [plain(k), typeof v === "number" ? v.toFixed(4) : show(v)])} /></Section>}
    </>
  );
}
