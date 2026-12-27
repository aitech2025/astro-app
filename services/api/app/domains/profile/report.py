"""A readable copy of a Vedic profile. It is built only from the result and adds nothing."""
from datetime import datetime
from typing import Any

from app.domains.profile.dashas import current

NOTE = ("*These are traditional astrological beliefs, not scientific facts or guarantees. "
        "Do not rely on them for health, legal or financial decisions.*")
_STATUS = {"present": "Present", "cancelled": "Formed, but an exception applies",
           "depends_on_birth_time": "Depends on the birth time"}


def _count(number: int, unit: str) -> str:
    return f"{number} {unit}{'' if number == 1 else 's'}"


def _show(value: Any) -> str:
    if value is None:
        return "Not known"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, float):
        return f"{value:.2f}"
    if isinstance(value, list):
        return ", ".join(map(_show, value)) or "None"
    return str(value)


def _table(heads: list[str], rows: list[list[Any]]) -> list[str]:
    return ["", "| " + " | ".join(heads) + " |", "|" + "---|" * len(heads),
            *("| " + " | ".join(map(_show, row)) + " |" for row in rows)]


def _dms(row: dict[str, Any]) -> str | None:
    return None if row["degree"] is None else f"{row['degree']}°{row['minute']:02}′{row['second']:02}″"


def _condition(p: dict[str, Any]) -> str:
    tags = [name.replace("_", " ") for name in ("combust", "vargottama", "pushkara_navamsa", "sandhi") if p[name]]
    motion = [p["motion"]] if p["motion"] in ("retrograde", "stationary") else []
    return ", ".join(motion + tags) or "-"


def _identity(r: dict[str, Any]) -> list[str]:
    i, signs = r["identity"], []
    for label, key in (("Moon sign (Janma Rashi)", "moon"), ("Ascendant (Lagna)", "ascendant"),
                       ("Sun sign (Surya Rashi)", "sun")):
        signs.append([label, i[f"{key}_sign"], i[f"{key}_sign_sanskrit"], i[f"{key}_sign_lord"],
                      i[f"{key}_sign_element"], i[f"{key}_sign_modality"]])
    star = [["Birth star (Janma Nakshatra)", i["nakshatra"]]]
    star += [[key.capitalize(), i[f"nakshatra_{key}"]]
             for key in ("pada", "lord", "deity", "symbol", "gana", "yoni", "nadi", "element")]
    return ["", "## Vedic identity", *_table(["", "Sign", "Sanskrit", "Lord", "Element", "Nature"], signs),
            *_table(["", ""], star + [["Varna (by Moon sign)", i["moon_sign_varna"]]])]


def _panchanga(r: dict[str, Any]) -> list[str]:
    p, m = r["panchanga"], r["panchanga"]["lunar_month"]
    rows = [["Tithi", p["tithi"] and f"{p['paksha']} {p['tithi']} ({p['tithi_number']})"],
            ["Weekday (Vara)", p["vara"] and f"{p['vara']} ({p['vara_english']})"],
            ["Yoga", p["nitya_yoga"]], ["Karana", p["karana"]],
            ["Sunrise", p["sunrise"] and p["sunrise"][11:19]], ["Sunset", p["sunset"] and p["sunset"][11:19]],
            ["Born by", p["born_by"]], ["Lunar month (Amanta)", m["amanta"]],
            ["Lunar month (Purnimanta)", m["purnimanta"]], ["Extra month (Adhika)", m["extra_month"]],
            ["Shaka year", m["shaka_year"]], ["Vikrama year", m["vikrama_year"]], ["Samvatsara", m["samvatsara"]],
            ["Season (Ritu)", m["ritu"] and f"{m['ritu']} ({m['ritu_english']})"], ["Ayana", p["ayana"]]]
    return ["", "## Panchanga at birth", *_table(["", ""], rows)]


def _kundli(r: dict[str, Any]) -> list[str]:
    planets = [[p["name"], p["sign"], _dms(p), p["nakshatra"] and f"{p['nakshatra']} {p['nakshatra_pada'] or ''}",
                p["house"], (p["dignity"] or "-").replace("_", " "), _condition(p)] for p in r["planets"]]
    out = ["", "## Planets", *_table(["Planet", "Sign", "Position", "Star and quarter", "House", "Dignity", "Notes"],
                                     planets), "", "## Houses"]
    houses = [[f"{h['house']}. {h['name']}", h["significations"], h["sign"], h["lord"], h["planets"],
               h["aspecting_planets"]] for h in r["houses"]]
    if r["ascendant"]["sign"] is None:
        out += ["", "Houses need a more certain birth time."]
    else:
        out += _table(["House", "About", "Sign", "Lord", "Planets", "Aspected by"], houses)
    names = [p["name"] for p in r["planets"]]
    charts = [[f"{c['chart']} {c['name']}", c["ascendant"]["sign"], *(p["sign"] for p in c["planets"])]
              for c in r["divisional_charts"]]
    return out + ["", "## Divisional charts", *_table(["Chart", "Ascendant", *names], charts)]


def _dashas(r: dict[str, Any], at: datetime) -> list[str]:
    v = r["dashas"]["vimshottari"]
    out = ["", "## Life periods (Vimshottari Dasha)", ""]
    if not v["available"]:
        return out + ["These need a birth time. The first period could be " + " or ".join(v["possible_first_lords"]) + "."]
    now = current(v, at)
    if now:
        out += [f"Running on {at:%d %B %Y}:", *_table(["Level", "Planet", "From", "To"],
                                                     [[p["level"], p["planet"], p["start"], p["end"]] for p in now])]
    if v["periods"]:
        b = v["balance"]
        out += ["", f"Left of the {v['first_lord']} period at birth: {_count(b['years'], 'year')}, "
                f"{_count(b['months'], 'month')} and {_count(b['days'], 'day')}."]
        if v["date_uncertainty_days"]:
            out.append(f"Dates could move by up to {v['date_uncertainty_days']} days, because the birth time is not exact.")
        out += _table(["Main period", "Years", "From", "To"],
                      [[p["planet"], p["years"], p["start"], p["end"]] for p in v["periods"]])
    return out


def _strengths(r: dict[str, Any]) -> list[str]:
    points = r["ashtakavarga"]
    rows = [[s["planet"], s["rupas"], s["required_rupas"], o["ishta_phala"], o["kashta_phala"],
             o["avasthas"]["by_degree"]] for s, o in zip(r["shadbala"], r["other_strengths"])]
    return ["", "## Strengths", *_table(["Planet", "Shadbala (rupas)", "Needed", "Ishta", "Kashta", "State"], rows),
            "", "Ashtakavarga points in each sign:",
            *_table(["", *points["signs"]], [["All planets", *(points["sarvashtakavarga"] or [None] * 12)]]),
            *_houses(r)]


def _houses(r: dict[str, Any]) -> list[str]:
    if r["ascendant"]["sign"] is None:
        return []
    parts = ("lord", "direction", "aspect", "occupants", "rising", "rupas")
    return ["", "House strength (Bhava Bala), in sixtieths of a rupa, with the total in rupas:",
            *_table(["House", "Lord", "Direction", "Aspects", "Planets in it", "Rising sign", "Total (rupas)"],
                    [[b["house"], *(b[part] for part in parts)] for b in r["bhava_bala"]])]


def _more_periods(r: dict[str, Any]) -> list[str]:
    saturn = r["saturn_periods"]
    if not saturn["available"]:
        return ["", "## Sade Sati and other periods", "", "These need a birth time."]
    out = ["", "## Sade Sati and Small Panoti", "", f"Saturn over and near the Moon sign, up to {saturn['until']}.",
           *_table(["Period", "Phase", "Saturn in", "From", "To"],
                   [[p["kind"], p["phase"] or "-", p["saturn_sign"], p["start"], p["end"] or f"after {saturn['until']}"]
                    for p in saturn["periods"]])]
    for title, key, name in (("Yogini Dasha", "yogini", "yogini"), ("Chara Dasha", "chara", "sign")):
        if r["dashas"][key].get("periods"):
            out += ["", f"## {title}", *_table(["Period", "Years", "From", "To"], [
                [p[name], p["years"], p["start"], p["end"]] for p in r["dashas"][key]["periods"]])]
    return out


def _kp(r: dict[str, Any]) -> list[str]:
    kp = r["kp"]
    if not kp["available"]:
        return []
    lords = ("sign_lord", "star_lord", "sub_lord", "sub_sub_lord")
    head = ["Sign lord", "Star lord", "Sub lord", "Sub-sub lord"]
    return ["", "## KP system", "", "A separate system with its own zodiac offset and houses, so positions differ slightly.",
            *_table(["Cusp", *head], [[c["house"], *(c[x] for x in lords)] for c in kp["cusps"]]),
            *_table(["Planet", "House", *head], [[p["name"], p["house"], *(p[x] for x in lords)] for p in kp["planets"]])]


def _yogas(r: dict[str, Any]) -> list[str]:
    out = ["", "## Yogas and doshas", ""]
    found = r["yogas"]["findings"]
    if found is None:
        return out + ["Waiting for an astrologer to approve the rules."]
    shown = [y for y in found if y["status"] in _STATUS]
    out.append("Draft rules, not yet approved by an astrologer. A yoga or dosha is a pattern, not a prediction.")
    out += _table(["Name", "Result", "Rule", "Exceptions that apply", "Source"],
                  [[y["name"], _STATUS[y["status"]], y["rule"], y["exceptions_met"] or "-", y["source"]] for y in shown])
    absent = [y["name"] for y in found if y["status"] == "absent"]
    partner = [y["name"] for y in found if y["status"] == "needs_partner"]
    return out + ["", f"Not present: {', '.join(absent) or 'none'}.", "",
                  f"Only meaningful between two people: {', '.join(partner)}."]


def _advanced(r: dict[str, Any]) -> list[str]:
    a = r["advanced"]
    rows = [[k["karaka"], k["planet"]] for k in a["chara_karakas"]]
    rows += [[key.replace("_", " ").capitalize(), a[key]] for key in
             ("karakamsha", "swamsha", "arudha_lagna", "upapada_lagna", "indu_lagna", "varnada_lagna",
              "maraka_planets", "yogakaraka_planets")]
    rows += [[key.replace("_", " ").capitalize(), a[key]["sign"]] for key in ("bhava_lagna", "hora_lagna", "ghati_lagna")]
    out = ["", "## Advanced", *_table(["", ""], rows + [["Badhaka", a["badhaka"]["planet"]]])]
    lucky = r["traditional"]["findings"]
    if lucky:
        out += ["", "## Traditional associations", "", "Folk associations, in draft. Gemstones are left out until reviewed.",
                *_table(["", ""], [[k.replace("_", " ").capitalize(), v] for k, v in lucky.items() if k not in ("withheld", "unfavourable")])]
    return out


def _calculation(r: dict[str, Any]) -> list[str]:
    s, rel = r["settings"], r["reliability"]
    out = ["", "## How this was calculated", "", *(f"- {w['text']}" for w in rel["warnings"])]
    moved = rel["changes_if_time_is_off_by"].get("5")
    if moved is not None:
        names = [path.removeprefix("divisional_charts.").replace(".", " ").replace("_", " ") for path in moved]
        out.append("- If the birth time were wrong by five minutes, this would change: "
                   f"{', '.join(names) or 'none of the main facts'}.")
    rows = [[k.replace("_", " ").capitalize(), v] for k, v in s.items()]
    rows += [["Engine", r["versions"]["engine"]], ["Planet positions", r["versions"]["ephemeris"]],
             ["Timezone data", r["versions"]["timezone_data"]], ["Result fingerprint", r["output_hash"][:16]]]
    return out + _table(["Setting", "Value"], rows)


def render(name: str, r: dict[str, Any], at: datetime) -> str:
    b = r["birth"]
    lines = [f"# Vedic profile: {name}", "",
             f"Born {b['date']} at {b['time'] or 'an unknown time'}, {b['place']['label']}.", "", NOTE,
             *(["", f"**{w['text']}**"] if (w := next(iter(r["reliability"]["warnings"]), None)) else []),
             *_identity(r), *_panchanga(r), *_kundli(r), *_dashas(r, at), *_more_periods(r), *_strengths(r), *_yogas(r),
             *_advanced(r), *_kp(r), *_calculation(r)]
    return "\n".join(lines) + "\n"
