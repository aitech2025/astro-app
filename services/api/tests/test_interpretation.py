import copy
import itertools
import json
import re
from datetime import date, datetime, time, timezone
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.api.birth_input import check_adult
from app.core.auth import get_current_account
from app.core.config import settings
from app.domains.astronomy.birth import BirthInput, UnsupportedPlace
from app.domains.astronomy.chart import Chart
from app.domains.interpretation import engine
from app.domains.interpretation.consolidation import consolidate
from app.domains.interpretation.evaluator import evaluate
from app.domains.interpretation.report import render, render_evidence
from app.domains.interpretation.rules import RulePack, load_pack
from app.domains.places.search import search_places
from app.domains.interpretation.summary import for_consumer, summarise
from app.domains.profile.moving import planets_on
from app.domains.profile.profile import build_profile
from app.main import app
from tests.engines import predict

PACK = load_pack("parashari-brihat-jataka")
REPOSITORY = Path(__file__).resolve().parents[3]
AS_OF = datetime(2026, 12, 27, tzinfo=timezone.utc)
# The three methods, their books and their technical terms.
METHOD_WORDS = re.compile(r"par[aā][sś][aā]r|\bKP\b|krishnamurti|pra[sś]h?na|jataka|for beginners|sub.lord|\bsystem", re.I)
BODIES = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def birth(at=time(12), precision="exact", uncertainty=None, latitude=17.38):
    return BirthInput(date(1990, 1, 1), at, precision, uncertainty, None, latitude, 78.46, "Asia/Kolkata")


def pack_of(*rules):
    return PACK.model_copy(update={"rules": list(rules)})


def rule(rule_id):
    return next(r for r in PACK.rules if r.rule_id == rule_id)


def chart(ascendant=0.0, **longitudes):
    return Chart(dict.fromkeys(BODIES, 0.0) | longitudes, dict.fromkeys(BODIES, 1.0), ascendant)


def test_every_quotation_is_in_the_knowledge_base():
    def words(text):
        return " ".join(text.split())
    files = {r.source.file for r in PACK.rules}
    texts = {f: words((REPOSITORY / f).read_text(encoding="utf-8")) for f in files}
    assert [r.rule_id for r in PACK.rules if words(r.source.quote) not in texts[r.source.file]] == []


def test_pack_rejects_unknown_operators_and_unnamed_approval():
    data = PACK.model_dump()
    data["rules"][0]["conditions"] = [{"op": "run_python", "code": "1"}]
    with pytest.raises(ValidationError):
        RulePack.model_validate(data)
    with pytest.raises(ValidationError):
        RulePack.model_validate(PACK.model_dump() | {"status": "approved"})


def test_work_rule_follows_the_worked_example_in_the_source():
    # Brihat Jataka X.1 note (c): Cancer rising, Mars in the Navamsa of Sagittarius, so Jupiter.
    c = chart(ascendant=95, Mars=28)
    assert c.lord_of_house(10, "Lagna") == "Mars"
    found = evaluate(pack_of(*[r for r in PACK.rules if "WORK-LAGNA" in r.rule_id]), [c], "career", True)
    assert [f.rule.rule_id for f in found.findings] == ["PAR-BJ-10.03.WORK-LAGNA-JUPITER"]
    assert (found.conclusion, found.abstention_reason) == ("abstained", "insufficient_evidence")


def test_strength_scales_and_cancels_an_effect():
    only = pack_of(rule("PAR-BJ-20.05.MOON-H11"))
    strong = evaluate(only, [chart(ascendant=90, Moon=40)], "money", True)
    assert (strong.conclusion, strong.findings[0].strength) == ("supportive", "full")
    weak = evaluate(only, [chart(ascendant=270, Moon=220)], "money", True)
    assert (weak.conclusion, weak.findings[0].status) == ("abstained", "cancelled")


def test_a_rule_that_holds_only_sometimes_does_not_count():
    only = pack_of(rule("PAR-BJ-20.05.MOON-H11"))
    charts = [chart(ascendant=90, Moon=40), chart(ascendant=120, Moon=40)]
    result = evaluate(only, charts, "money", True)
    assert (result.conclusion, result.abstention_reason) == ("abstained", "birth_time_too_uncertain")
    assert result.findings[0].status == "uncertain"


LEVELS = ("supportive", "mixed", "cautionary", "abstained")


def expected(conclusions):
    s, m, c = (conclusions.count(k) for k in LEVELS[:3])
    if s + m + c == 0:
        return "No prediction", None
    if s + m + c == 1:
        return "One system only", next(x for x in conclusions if x != "abstained")
    if s and c:
        return "Systems differ", "mixed"
    if m == 0 or s + c == 0:
        return "Systems agree", "supportive" if s else "cautionary" if c else "mixed"
    side = "supportive" if s else "cautionary"
    return "Partly agree", side if s + c > m else "mixed"


@pytest.mark.parametrize("combination", itertools.product(LEVELS, repeat=3), ids="-".join)
def test_all_64_consolidation_cases(combination):
    result = consolidate(dict(zip(("parashari", "kp", "prashna"), combination)))
    assert (result.label, result.outcome) == expected(combination)
    assert result.answered == 3 - combination.count("abstained")


def test_prediction_is_reproducible_and_lists_every_system():
    first, second = predict(birth(), AS_OF, True), predict(birth(), AS_OF, True)
    assert first == second and len(first["result_hash"]) == 64
    assert first["systems"]["parashari"]["chart"]["rising_sign"] == "Pisces"
    career = first["predictions"][0]
    assert career["systems_answered"] == 2
    assert [s["system"] for s in career["systems"]] == ["parashari", "kp", "prashna"]
    assert all(f["source"]["locator"] for p in first["predictions"] for s in p["systems"]
               for f in s["findings"])


def test_unknown_time_never_yields_time_dependent_facts():
    result = predict(birth(None, "unknown"), AS_OF, True)
    assert result["utc_instant"] is None and result["systems"]["parashari"]["chart"]["rising_sign"] is None
    assert all(p["house"] is None and p["longitude"] is None for p in result["systems"]["parashari"]["chart"]["planets"])
    assert result["systems"]["parashari"]["chart"]["planets"][1]["possible_signs"] == ["Capricorn", "Aquarius"]
    assert {s["abstention_reason"] for p in result["predictions"] for s in p["systems"][:2]} == {
        "birth_time_needed"}
    assert result["systems"]["kp"]["chart"] is None
    assert all(m["house"] is None for m in result["systems"]["parashari"]["movements"])
    assert result["systems"]["parashari"]["current_period"] is None


def test_approximate_time_agrees_with_every_exact_time_inside_it():
    wide = predict(birth(time(12), "approximate", 30), AS_OF, True)
    applied = {f["rule_id"] for p in wide["predictions"] for s in p["systems"] for f in s["findings"]
               if f["status"] == "applied"}
    assert applied
    for at in (time(11, 31), time(12), time(12, 29)):
        exact = predict(birth(at), AS_OF, True)
        assert applied <= {f["rule_id"] for p in exact["predictions"]
                           for s in p["systems"] for f in s["findings"] if f["status"] == "applied"}


def test_draft_rules_are_off_unless_allowed():
    result = predict(birth(), AS_OF, False)
    assert result["systems"]["parashari"]["chart"]["rising_sign"] == "Pisces" and result["themes"] == []
    assert {s["abstention_reason"] for p in result["predictions"] for s in p["systems"][:2]} == {
        "no_approved_rules"}
    assert result["systems"]["parashari"]["movements"] == []
    assert type(settings).model_fields["allow_draft_rules"].default is False


def test_polar_birthplace_is_refused():
    with pytest.raises(UnsupportedPlace):
        predict(birth(latitude=70), AS_OF, True)


@pytest.mark.parametrize("allow", [True, False])
@pytest.mark.parametrize("details", [birth(), birth(None, "unknown"), birth(time(12), "rounded")])
def test_report_renders_and_makes_no_accuracy_claim(details, allow):
    for write in (render, render_evidence):
        text = write("Sample", "1 January 1990", "Hyderabad", predict(details, AS_OF, allow))
        assert "Draft" in text and "None" not in text and "%" not in text


@pytest.mark.parametrize("allow", [True, False])
@pytest.mark.parametrize("details", [birth(), birth(None, "unknown"), birth(time(12), "approximate", 90)])
def test_people_never_see_which_methods_were_used(details, allow):
    result = predict(details, AS_OF, allow)
    for shown in (json.dumps(for_consumer(result), ensure_ascii=False), render("Sample", "", "", result)):
        assert not METHOD_WORDS.search(shown), METHOD_WORDS.search(shown)


def test_a_reading_saved_by_an_earlier_engine_is_shown_the_same_way():
    result = predict(birth(), AS_OF, True)
    old = {k: v for k, v in result.items() if k not in ("consumer", "calculation")}
    assert for_consumer(old) == summarise(old) == result["consumer"]


def test_the_summary_covers_both_sides_and_adds_nothing():
    result = predict(birth(), AS_OF, True)
    told = result["consumer"]
    known = {f["text"] for p in result["predictions"] for s in p["systems"] for f in s["findings"]
             if f["status"] == "applied"}
    shown = {p["text"] for a in told["areas"] for p in a["points"]} | {t for a in told["areas"] for t in a["themes"]}
    assert shown == known
    career = told["areas"][0]
    assert (career["outcome"], {p["kind"] for p in career["points"]}) == ("mixed", {"favourable", "cautionary"})
    assert any(line.startswith("In favour: ") for line in told["summary"])
    assert any(line.startswith("Take care: ") for line in told["summary"])


def test_the_summary_says_when_the_birth_time_is_missing():
    told = predict(birth(None, "unknown"), AS_OF, True)["consumer"]
    assert told["summary"] == ["Predictions need a more exact time of birth."]
    assert {(a["outcome"], a["answer"]) for a in told["areas"]} == {(None, "This needs the time of birth.")}
    off = predict(birth(), AS_OF, False)["consumer"]
    assert (off["predictions_available"], off["areas"], off["summary"]) == (False, [], [])


def test_predictions_rest_on_the_saved_calculation_alone():
    profile = build_profile(birth(), "Hyderabad", True)
    result = engine.predict(profile, planets_on(AS_OF), AS_OF, True)
    assert result["calculation"]["output_hash"] == profile["output_hash"]
    moved = copy.deepcopy(profile)
    moved["candidates"]["moments"][0]["ascendant"] += 30
    changed = engine.predict(moved, planets_on(AS_OF), AS_OF, True)
    assert changed["systems"]["parashari"]["chart"]["rising_sign"] == "Aries"
    assert changed["systems"]["kp"] == result["systems"]["kp"]


def test_place_search():
    assert search_places("Hyderabad")[0].label == "Hyderabad, Telangana, India"
    assert search_places("bombay")[0].name == "Mumbai"
    assert search_places("Aurangabad, Bihar")[0].region == "Bihar"
    assert search_places("zzzz") == [] and search_places(" ") == []


def test_adults_only():
    check_adult(date(2008, 12, 27), date(2026, 12, 27))
    for day in (date(2008, 12, 28), date(2999, 1, 1)):
        with pytest.raises(HTTPException):
            check_adult(day, date(2026, 12, 27))


PAYLOAD = {"display_name": "Sample", "birth_date": "1990-01-01", "local_birth_time": "12:00",
           "time_precision": "exact", "place": {"label": "Hyderabad", "latitude": 17.38,
                                                 "longitude": 78.46, "iana_timezone": "Asia/Kolkata"}}


def test_api_needs_sign_in():
    client = TestClient(app)
    assert client.post("/api/v1/predictions/preview", json=PAYLOAD).status_code == 401
    assert client.get("/api/v1/places", params={"q": "Pune"}).status_code == 401


def test_api_preview_and_places():
    app.dependency_overrides[get_current_account] = lambda: None
    try:
        client = TestClient(app)
        reply = client.post("/api/v1/predictions/preview", json=PAYLOAD)
        assert reply.status_code == 200
        assert reply.json()["result"]["chart"]["rising_sign"] == "Pisces" and not METHOD_WORDS.search(reply.text)
        assert client.get("/api/v1/places", params={"q": "Pune"}).json()[0]["iana_timezone"] == "Asia/Kolkata"
        child = client.post("/api/v1/predictions/preview", json=PAYLOAD | {"birth_date": "2020-01-01"})
        old = client.post("/api/v1/predictions/preview", json=PAYLOAD | {"birth_date": "1850-01-01"})
        assert (child.status_code, old.status_code) == (422, 422)
    finally:
        app.dependency_overrides.clear()
