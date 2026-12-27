"""A plain-language report built only from a stored result. It adds no findings of its own."""
from typing import Any

_OUTCOME = {"supportive": "Mostly favourable", "mixed": "Mixed", "cautionary": "Take care", None: "No overall reading"}
_REASON = {
    "birth_time_needed": "The answer depends on the time of birth, which is not known.",
    "birth_time_too_uncertain": "The answer changes within the range given for the time of birth.",
    "insufficient_evidence": "The rules that matched describe themes but point in no direction.",
    "no_approved_rules": "No approved rules are available yet.",
}
_DIRECTION = {"favourable": "In favour", "cautionary": "Take care", "mixed": "Both ways"}
_STRENGTH = {None: "", "not graded": "", "varies": " (strength depends on the exact time)"}


def _line(f: dict[str, Any]) -> str:
    strength = _STRENGTH.get(f["strength"], f" (strength: {f['strength']})")
    return f"{f['text']}{strength} [{f['source']['locator'].split(') ')[-1]}]"


def render(name: str, birth: str, place: str, result: dict[str, Any]) -> str:
    chart, out = result["chart"], [f"# Reading for {name}", "", f"Born {birth}, {place}", ""]
    if result["versions"]["rule_pack_status"] == "draft":
        out += ["> **Draft.** An astrologer has not reviewed these rules yet. "
                "This is traditional interpretation, not a proven forecast.", ""]
    rising = chart["rising_sign"] or "not known without a reliable birth time"
    moon = next(p for p in chart["planets"] if p["name"] == "Moon")
    moon_star = f", in the star {moon['nakshatra']}" if moon["nakshatra"] else ""
    out += [f"- **Rising sign:** {rising}",
            f"- **Moon sign:** {' or '.join(moon['possible_signs'])}{moon_star}"]
    now = result["current_period"]
    out.append(f"- **Current life period:** {now['main_planet']}, sub-period {now['sub_planet']}, "
               f"{now['start']} to {now['end']}{_uncertain(now)}" if now else
               "- **Current life period:** cannot be fixed without a more exact birth time")
    if result["themes"]:
        out += ["", "## Character", ""] + [f"- {_line(f)}" for f in result["themes"]]
    for p in result["predictions"]:
        own = p["systems"][0]
        out += ["", f"## {p['topic'].capitalize()}: {_OUTCOME[p['outcome']]}", "",
                f"{p['agreement_label']} ({p['systems_answered']} of 3)."]
        if own["abstention_reason"]:
            out.append(_REASON[own["abstention_reason"]])
        applied = [f for f in own["findings"] if f["status"] == "applied"]
        out.append("")
        out += [f"- **{_DIRECTION[f['direction']]}:** {_line(f)}" for f in applied if f["direction"] in _DIRECTION]
        out += list(dict.fromkeys(f"- {_line(f)}" for f in applied if f["direction"] == "descriptive"))
        cancelled = [f for f in own["findings"] if f["status"] == "cancelled"]
        out += [f"- Set aside, because {f['planet']}'s position cancels it: {_line(f)}" for f in cancelled]
        open_ = sum(f["status"] in ("uncertain", "needs_birth_time") for f in own["findings"])
        if open_:
            out.append(f"- {open_} more rules could apply, depending on the exact birth time.")
        if p["timing"]:
            out += ["", "Periods linked to these themes:", ""]
            out += [f"- {w['start']} to {w['end']} ({w['main_planet']}, sub-period {w['sub_planet']}){_uncertain(w)}"
                    for w in p["timing"]]
    out += ["", "## Planet positions", "", "| Planet | Sign | Degrees in sign | House | Star | Navamsa |", "|---|---|---|---|---|---|"]
    for p in chart["planets"]:
        degrees = "-" if p["longitude"] is None else f"{p['longitude'] % 30:.2f}°"
        star = f"{p['nakshatra']} {p['pada']}" if p["nakshatra"] else "-"
        out.append(f"| {p['name']}{' (retrograde)' if p['retrograde'] and p['name'] not in ('Rahu', 'Ketu') else ''} "
                   f"| {' or '.join(p['possible_signs'])} | {degrees} | {p['house'] or '-'} | {star} | {p['navamsa_sign'] or '-'} |")
    s, v = result["settings"], result["versions"]
    out += ["", f"Settings: {s['ayanamsha'].capitalize()} ayanamsha, whole-sign houses, {s['nodes']} nodes. "
            f"Planets: {v['ephemeris']}. Rules: {v['rule_pack']}, Brihat Jataka (Aiyar, 1905).", ""]
    return "\n".join(out)


def _uncertain(window: dict[str, Any]) -> str:
    days = window["date_uncertainty_days"]
    return f", give or take {days} days" if days else ""
