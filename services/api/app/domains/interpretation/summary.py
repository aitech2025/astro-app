"""What a consumer reads: one summary, and one answer for each area of life.

Built only from a stored result, by fixed wording. It adds no findings, and names no method, rule or source.
Those stay in the stored result for review.
"""
from datetime import date
from typing import Any

AREAS = {"career": "Career", "money": "Money", "home": "Home life", "learning": "Learning",
         "others": "Getting on with others"}
_OUTCOME = {"supportive": "{} mostly favourable", "mixed": "{} both support and strain",
            "cautionary": "{} patience and care"}
_VERB = {"supportive": ("looks", "look"), "mixed": ("shows", "show"), "cautionary": ("calls for", "call for")}
_AGREEMENT = {"Systems agree": "The signs agree.", "Partly agree": "The signs partly agree.",
              "Systems differ": "The signs pull in different directions, so both sides are given.",
              "One system only": "This rests on fewer signs than some other answers."}
_KINDS = ("favourable", "cautionary", "mixed")
_FAINT = "less than one quarter"
_WORK = "Suited work: "


def predictions_are_off(result: dict[str, Any]) -> bool:
    return any(s["abstention_reason"] == "no_approved_rules" for p in result["predictions"] for s in p["systems"])


def summarise(result: dict[str, Any]) -> dict[str, Any]:
    main = result["systems"]["parashari"]
    today = result["as_of"][:10]
    off = predictions_are_off(result)
    areas = [_area(p, today) for p in result["predictions"]]
    return {
        "as_of": result["as_of"],
        "birth_time_known": result["birth_time_known"],
        "draft": "draft" in {s["rule_pack_status"] for s in result["systems"].values()},
        "predictions_available": not off,
        "summary": [] if off else _overall(areas),
        "areas": [] if off else areas,
        "character": list(dict.fromkeys(f["text"] for f in result["themes"])),
        "chart": {"rising_sign": main["chart"]["rising_sign"],
                  "planets": [{k: p[k] for k in ("name", "longitude", "possible_signs", "house", "nakshatra", "pada",
                                                 "retrograde")} for p in main["chart"]["planets"]]},
        "current_period": main["current_period"],
        "movements": [{k: m[k] for k in ("planet", "sign", "house", "direction")} for m in main["movements"]],
    }


def for_consumer(result: dict[str, Any]) -> dict[str, Any]:
    """The words saved with the reading. Readings saved before engine 0.3 get them now."""
    return result.get("consumer") or summarise(result)


def _area(prediction: dict[str, Any], today: str) -> dict[str, Any]:
    outcome, found = prediction["outcome"], [f for s in prediction["systems"] for f in s["findings"]
                                             if f["status"] == "applied"]
    # The clearest sign wins when two lead to the same words, and faint ones come last.
    faint: dict[tuple[str, str], bool] = {}
    for f in found:
        if f["direction"] in _KINDS:
            key = (f["direction"], f["text"])
            faint[key] = faint.get(key, True) and f["strength"] == _FAINT
    points = sorted(faint, key=lambda point: (_KINDS.index(point[0]), faint[point]))
    title = AREAS[prediction["topic"]]
    return {
        "topic": prediction["topic"], "title": title, "outcome": outcome,
        "answer": _lead([title], outcome) if outcome else _why_not(prediction),
        "agreement": _AGREEMENT.get(prediction["agreement_label"]),
        "points": [{"kind": kind, "text": text, "faint": faint[kind, text]} for kind, text in points],
        "themes": list(dict.fromkeys(f["text"] for f in found if f["direction"] == "descriptive")),
        "periods": _periods(prediction, today),
        "needs_better_time": any(s["abstention_reason"] in ("birth_time_needed", "birth_time_too_uncertain")
                                 for s in prediction["systems"]),
    }


def _why_not(prediction: dict[str, Any]) -> str:
    reasons = {s["abstention_reason"] for s in prediction["systems"]}
    if "birth_time_needed" in reasons:
        return "This needs the time of birth."
    if "birth_time_too_uncertain" in reasons:
        return "The answer changes within the range given for the time of birth."
    return "This chart gives no clear direction here."


def _lead(titles: list[str], outcome: str) -> str:
    names = _join([titles[0], *(t[0].lower() + t[1:] for t in titles[1:])])
    return f"{names} {_OUTCOME[outcome].format(_VERB[outcome][len(titles) > 1])}."


def _periods(prediction: dict[str, Any], today: str) -> list[dict[str, Any]]:
    """One list of dates. Where two answers name the same period, only the days they share are given."""
    if prediction["shared_timing"]:
        found = [_dates(w) for w in prediction["shared_timing"]]
    else:
        same: dict[tuple[str, str], list[dict[str, Any]]] = {}
        for system in prediction["systems"]:
            for window in system["timing"]:
                same.setdefault((window["main_planet"], window["sub_planet"]), []).append(window)
        found = [{"start": max(w["start"] for w in ws), "end": min(w["end"] for w in ws),
                  "date_uncertainty_days": max(w["date_uncertainty_days"] for w in ws)} for ws in same.values()]
    return [w | {"now": w["start"] <= today < w["end"]}
            for w in sorted(found, key=lambda w: w["start"]) if w["start"] < w["end"]]


def _dates(window: dict[str, Any]) -> dict[str, Any]:
    return {k: window[k] for k in ("start", "end", "date_uncertainty_days")}


def _overall(areas: list[dict[str, Any]]) -> list[str]:
    said = []
    for outcome in _OUTCOME:
        titles = [a["title"] for a in areas if a["outcome"] == outcome]
        if titles:
            said.append(_lead(titles, outcome))
    if not said:
        return ["There is not enough here for a prediction." if not any(a["needs_better_time"] for a in areas)
                else "Predictions need a more exact time of birth."]
    for kind, opening in (("favourable", "In favour"), ("cautionary", "Take care")):
        texts: list[str] = []
        for area in areas:
            if area["outcome"]:
                # One per area, passing over what an earlier area already said.
                texts += [p["text"] for p in area["points"] if p["kind"] == kind and p["text"] not in texts][:1]
        if texts:
            said.append(f"{opening}: {_phrases(texts)}.")
    work = [t.removeprefix(_WORK) for a in areas for t in a["themes"] if t.startswith(_WORK)]
    if work:
        said.append(f"Work that suits this chart: {_phrases(work)}.")
    if timing := _timing(areas):
        said.append(timing)
    return said


def _timing(areas: list[dict[str, Any]]) -> str | None:
    """The earliest period not yet over, and every area it belongs to."""
    dated = [(p["start"], p["end"], p["now"], a["title"]) for a in areas for p in a["periods"] if a["outcome"]]
    if not dated:
        return None
    start, end, now, _ = min(dated)
    titles = [title for s, e, _, title in dated if (s, e) == (start, end)]
    names = _join([t.lower() for t in titles])
    if now:
        return f"The present period, until {_month(end)}, is linked with {names}."
    return f"The next period linked with {names} runs from {_month(start)} to {_month(end)}."


def _month(iso: str) -> str:
    return f"{date.fromisoformat(iso):%B %Y}"


def _phrases(texts: list[str]) -> str:
    return "; ".join(t[0].lower() + t[1:].rstrip(".") for t in texts)


def _join(names: list[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"
