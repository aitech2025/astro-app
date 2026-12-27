"""Reports built only from a stored result: one for the person, and one with the evidence for reviewers."""
from typing import Any

from app.domains.interpretation.summary import AREAS, for_consumer

_OUTCOME = {"supportive": "Mostly favourable", "mixed": "Mixed", "cautionary": "Take care", None: "No overall reading"}
_REASON = {
    "birth_time_needed": "The answer depends on the time of birth, which is not known.",
    "birth_time_too_uncertain": "The answer changes within the range given for the time of birth.",
    "insufficient_evidence": "The rules that matched describe themes but point in no direction.",
    "topic_not_covered": "This system has no rules for this area yet.",
    "no_approved_rules": "No approved rules are available yet.",
    "no_question": "This system answers a question asked at a set moment. It is not built yet.",
}
_DIRECTION = {"favourable": "In favour", "cautionary": "Take care", "mixed": "Both ways"}
_SYSTEM = {"parashari": "Parāśari", "kp": "KP", "prashna": "Praśna"}
_MOVEMENT = {"favourable": "Helpful", "cautionary": "Testing", "balanced": "Even"}
_STRENGTH = {None: "", "not graded": "", "varies": " (strength depends on the exact time)"}


def _line(f: dict[str, Any]) -> str:
    strength = _STRENGTH.get(f["strength"], f" (strength: {f['strength']})")
    return f"{f['text']}{strength} [{f['source']['locator'].split(') ')[-1]}]"


def _finding_lines(system: dict[str, Any]) -> list[str]:
    applied = [f for f in system["findings"] if f["status"] == "applied"]
    out = [f"- **{_DIRECTION[f['direction']]}:** {_line(f)}" for f in applied if f["direction"] in _DIRECTION]
    out += dict.fromkeys(f"- {_line(f)}" for f in applied if f["direction"] == "descriptive")
    out += [f"- Set aside, because {f['planet']}'s position cancels it: {_line(f)}"
            for f in system["findings"] if f["status"] == "cancelled"]
    open_ = sum(f["status"] in ("uncertain", "needs_birth_time") for f in system["findings"])
    if open_:
        out.append(f"- {open_} more rules could apply, depending on the exact birth time.")
    return out


def _prediction_lines(prediction: dict[str, Any]) -> list[str]:
    out = ["", f"## {AREAS[prediction['topic']]}: {_OUTCOME[prediction['outcome']]}", "",
           f"{prediction['agreement_label']} ({prediction['systems_answered']} of 3)."]
    if prediction["shared_timing"]:
        out += ["", "Periods that the agreeing systems share:", ""]
        out += [f"- {w['start']} to {w['end']}{_uncertain(w)}" for w in prediction["shared_timing"]]
    for system in prediction["systems"]:
        answer = "No answer" if system["conclusion"] == "abstained" else _OUTCOME[system["conclusion"]]
        out += ["", f"### {_SYSTEM[system['system']]}: {answer}", ""]
        if system["abstention_reason"]:
            out.append(_REASON[system["abstention_reason"]])
        findings = _finding_lines(system)
        out += ["", *findings] if findings and system["abstention_reason"] else findings
        if system["timing"]:
            out += ["", "Periods linked to this:", ""]
            out += [f"- {w['start']} to {w['end']} ({w['main_planet']}, sub-period {w['sub_planet']})"
                    f"{_uncertain(w)}" for w in system["timing"]]
    return out


def _movement_lines(movements: list[dict[str, Any]], as_of: str) -> list[str]:
    if not movements:
        return []
    out = ["", f"## Planet movements on {as_of[:10]}", "",
           "How each planet's present sign relates to the birth chart (Brihat Jataka IX). "
           "This does not change the readings above.", "",
           "| Planet | Now in | House | Helpful points | Effect |", "|---|---|---|---|---|"]
    for m in movements:
        points = "-" if m["points_of_8"] is None else f"{m['points_of_8']} of 8"
        meaning = "Depends on the birth time" if m["direction"] is None else _MOVEMENT[m["direction"]]
        out.append(f"| {m['planet']} | {m['sign']} | {m['house'] or '-'} | {points} "
                   f"| {meaning}{', at full strength' if m['full_effect'] else ''} |")
    return out


def _chart_lines(chart: dict[str, Any]) -> list[str]:
    out = ["", "## Planet positions", "",
           "| Planet | Sign | Degrees in sign | House | Star | Navamsa |", "|---|---|---|---|---|---|"]
    for p in chart["planets"]:
        degrees = "-" if p["longitude"] is None else f"{p['longitude'] % 30:.2f}°"
        star = f"{p['nakshatra']} {p['pada']}" if p["nakshatra"] else "-"
        back = " (retrograde)" if p["retrograde"] and p["name"] not in ("Rahu", "Ketu") else ""
        out.append(f"| {p['name']}{back} | {' or '.join(p['possible_signs'])} | {degrees} "
                   f"| {p['house'] or '-'} | {star} | {p['navamsa_sign'] or '-'} |")
    return out


def _kp_lines(chart: dict[str, Any] | None) -> list[str]:
    if chart is None:
        return []

    def houses(found: list[int] | None) -> str:
        return "varies" if found is None else ", ".join(map(str, found)) or "-"

    out = ["", "## KP house cusps", "", "| House | Degrees | Sign lord | Star lord | Sub lord |",
           "|---|---|---|---|---|"]
    out += [f"| {c['house']} | {c['longitude']:.2f}° | {c['sign_lord'] or 'varies'} "
            f"| {c['star_lord'] or 'varies'} | {c['sub_lord'] or 'varies'} |" for c in chart["cusps"]]
    out += ["", "## KP planets", "", "| Planet | House | Star lord | Sub lord | Houses by star | Houses by sub |",
            "|---|---|---|---|---|---|"]
    out += [f"| {p['name']} | {p['house'] or 'varies'} | {p['star_lord'] or 'varies'} "
            f"| {p['sub_lord'] or 'varies'} | {houses(p['signifies_by_star'])} "
            f"| {houses(p['signifies_by_sub'])} |" for p in chart["planets"]]
    return out


def render_evidence(name: str, birth: str, place: str, result: dict[str, Any]) -> str:
    main, systems = result["systems"]["parashari"], result["systems"]
    chart, now = main["chart"], main["current_period"]
    out = [f"# Evidence for the reading of {name}", "", f"Born {birth}, {place}", ""]
    if "draft" in {s["rule_pack_status"] for s in systems.values()}:
        out += ["> **Draft.** An astrologer has not reviewed these rules yet. "
                "This is traditional interpretation, not a proven forecast.", ""]
    moon = next(p for p in chart["planets"] if p["name"] == "Moon")
    moon_star = f", in the star {moon['nakshatra']}" if moon["nakshatra"] else ""
    out += [f"- **Rising sign:** {chart['rising_sign'] or 'not known without a reliable birth time'}",
            f"- **Moon sign:** {' or '.join(moon['possible_signs'])}{moon_star}",
            f"- **Current life period:** {now['main_planet']}, sub-period {now['sub_planet']}, "
            f"{now['start']} to {now['end']}{_uncertain(now)}" if now else
            "- **Current life period:** cannot be fixed without a more exact birth time"]
    if systems["kp"]["chart"]:
        out.append("- **Birth time:** KP depends on it closely. A few minutes' difference can change its answer.")
    if result["themes"]:
        out += ["", "## Character", ""] + [f"- {_line(f)}" for f in result["themes"]]
    for prediction in result["predictions"]:
        out += _prediction_lines(prediction)
    out += _movement_lines(main["movements"], result["as_of"])
    out += _chart_lines(chart) + _kp_lines(systems["kp"]["chart"])
    out += ["", f"Planets: {result['versions']['ephemeris']}.", ""]
    out += [f"- {_SYSTEM[name]}: {s['settings']['ayanamsha'].capitalize()} ayanamsha, "
            f"{s['settings']['houses'].replace('_', '-').replace('placidus', 'Placidus')} houses, {s['settings']['nodes']} nodes. "
            f"Rules: {s['rule_pack']}." for name, s in systems.items() if s["settings"]]
    return "\n".join([*out, ""])


def _uncertain(window: dict[str, Any]) -> str:
    days = window["date_uncertainty_days"]
    return f", give or take {days} days" if days else ""


_POINT = {"favourable": "In favour", "cautionary": "Take care", "mixed": "Both ways"}


def render(name: str, birth: str, place: str, result: dict[str, Any]) -> str:
    """What the app shows: no method, rule or source is named."""
    told = for_consumer(result)
    out = [f"# Reading for {name}", "", f"Born {birth}, {place}", "",
           "> " + ("**Draft.** An astrologer has not reviewed the rules yet. " if told["draft"] else "")
           + "This is traditional interpretation, not a proven forecast."]
    if told["predictions_available"]:
        out += ["", "## In short", "", *(f"- {line}" for line in told["summary"])]
    else:
        out += ["", "Predictions are off until an astrologer has approved the rules."]
    for area in told["areas"]:
        out += ["", f"## {area['title']}: {_OUTCOME[area['outcome']]}", "",
                " ".join(filter(None, (area["answer"], area["agreement"]))), ""]
        out += [f"- **{_POINT[p['kind']]}:** {p['text']}{' (a faint sign)' if p['faint'] else ''}" for p in area["points"]]
        out += [f"- {text}" for text in area["themes"]]
        out += [f"- Linked period: {w['start']} to {w['end']}{_uncertain(w)}" for w in area["periods"]]
    if told["character"]:
        out += ["", "## Character", "", *(f"- {text}" for text in told["character"])]
    return "\n".join([*out, ""])
