"""KP facts and rules, checked against worked examples in Astrology for Beginners, volume 4."""
import json
import re
from datetime import date, datetime, time, timezone
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.domains.astronomy import ashtakavarga
from app.domains.astronomy.chart import Chart
from app.domains.astronomy.ephemeris import geocentric_latitude, krishnamurti_ayanamsha, sky_at
from app.domains.astronomy.kp import KpChart, lords_of
from app.domains.astronomy.vimshottari import ORDER
from app.domains.interpretation.consolidation import shared_windows
from app.domains.interpretation.engine import BirthInput, predict
from app.domains.interpretation.evaluator import evaluate
from app.domains.interpretation.rules import RulePack, load_pack
from app.domains.interpretation.systems import READERS
from app.domains.interpretation.systems.base import Request

PACK = load_pack("kp-astrology-for-beginners")
REPOSITORY = Path(__file__).resolve().parents[3]
AS_OF = datetime(2026, 12, 27, tzinfo=timezone.utc)


def degrees(text):
    d, m, s = map(int, text.split("-"))
    return d + m / 60 + s / 3600


def book_chart(cusps, planets):
    longitude = {p: degrees(x) for p, x in planets.items()}
    return KpChart(longitude, dict.fromkeys(longitude, 1.0), tuple(degrees(c) for c in cusps))


# PDF pages 672 and 673. The scan garbles cusps 9 and 10; they are the opposites of 3 and 4.
FIRST = book_chart(
    ("134-45-46", "164-34-12", "195-39-35", "226-6-33", "255-33-9", "284-55-43",
     "314-45-46", "344-34-12", "15-39-35", "46-6-33", "75-33-9", "104-55-43"),
    {"Sun": "78-19-53", "Moon": "76-46-4", "Mars": "67-3-51", "Mercury": "88-21-56",
     "Jupiter": "349-31-32", "Venus": "123-27-11", "Saturn": "153-32-50",
     "Rahu": "319-57-20", "Ketu": "139-57-20"})
# PDF pages 683 and 684.
SECOND = book_chart(
    ("149-19-51", "179-34-47", "210-8-49", "239-51-53", "269-12-39", "299-7-0",
     "329-19-51", "359-34-47", "30-8-49", "59-51-53", "89-12-39", "119-7-0"),
    {"Sun": "222-6-20", "Moon": "275-3-5", "Mars": "257-1-2", "Mercury": "233-52-4",
     "Jupiter": "65-34-8", "Venus": "268-40-53", "Saturn": "317-29-15",
     "Rahu": "41-11-21", "Ketu": "221-11-21"})


def test_first_worked_table_of_significators():
    # PDF page 680, with one difference. The book gives Saturn's sub column as 1, 6, 7. But Rahu is in
    # the seventh house, and pages 674 and 687 say that a node in a house takes it from the owner.
    assert {p: (sorted(FIRST.star_level[p]), sorted(FIRST.sub_level[p])) for p in FIRST.longitude} == {
        "Sun": ([1, 6, 7], [11]), "Moon": ([1, 6, 7, 11], [1, 11]),
        "Mars": ([1, 4, 6, 7, 9, 10], [1, 6, 7]), "Mercury": ([5, 8], [1, 11]),
        "Jupiter": ([2, 11], [1, 11]), "Venus": ([1, 11], [1, 6, 7]), "Saturn": ([11], [1, 6]),
        "Rahu": ([1, 6, 7], [4, 9, 10]), "Ketu": ([3, 12], [1, 6, 7])}


def test_second_worked_table_of_significators():
    # PDF page 690. Its star column for Saturn, Rahu and Ketu is left out: the book there treats Rahu,
    # which is in Taurus, as standing in a sign of Saturn, and so disagrees with its own method.
    star = {"Sun": [6, 7], "Moon": [1, 3], "Mars": [5], "Mercury": [2, 3, 11],
            "Jupiter": [4, 8, 10], "Venus": [1, 3]}
    assert {p: sorted(SECOND.star_level[p]) for p in star} == star
    assert {p: sorted(h) for p, h in SECOND.sub_level.items()} == {
        "Sun": [1, 3], "Moon": [5, 9], "Mars": [1, 3], "Mercury": [5], "Jupiter": [1, 3],
        "Venus": [5], "Saturn": [6, 7], "Rahu": [5], "Ketu": [1, 3]}


def test_cusps_match_the_worked_birth_in_the_source():
    # PDF pages 618 to 624: Calcutta, 4 April 1969, 06:43 IST. The book rounds the ayanamsha to a minute.
    sky = sky_at((datetime(1969, 4, 4, 1, 13, tzinfo=timezone.utc),), geocentric_latitude(22 + 34 / 60),
                 88.4, krishnamurti_ayanamsha)
    book = {1: "13-41-35", 2: "43-34-11", 3: "68-44-56", 10: "273-27-45", 11: "301-19-51", 12: "335-13-18"}
    assert all(abs(sky.cusps[h - 1, 0] - degrees(x)) < 1 / 60 for h, x in book.items())


def test_the_zodiac_has_249_subdivisions():
    edges = {Fraction(30 * s) for s in range(12)}
    for star in range(27):
        at = Fraction(40 * star, 3)
        for step in range(9):
            edges.add(at)
            at += Fraction(40, 3) * ORDER[(star + step) % 9][1] / 120
    assert len(edges) == 249
    assert lords_of(0.0) == lords_of(0.04) and lords_of(0.0).sub == "Ketu"
    assert (lords_of(0.77).sub, lords_of(0.78).sub, lords_of(13.34).star) == ("Ketu", "Venus", "Venus")


def test_every_rule_points_to_a_page_and_quotes_nothing():
    for source in [r.source for r in PACK.rules] + [p.source for p in PACK.periods]:
        page = re.search(r"PDF p\. (\d+)$", source.locator)[1]
        assert f"## PDF page {page}\n" in (REPOSITORY / source.file).read_text(encoding="utf-8")
        assert source.quote is None


def test_a_pack_cannot_use_another_systems_conditions():
    data = PACK.model_dump()
    data["rules"][0]["conditions"] = [
        {"op": "in_house", "planet": "Sun", "houses": [1], "reference": "Lagna"}]
    with pytest.raises(ValidationError):
        RulePack.model_validate(data)


def test_judgement_of_the_first_chart():
    assert [FIRST.cusp_lords[h].sub for h in (2, 10)] == ["Jupiter", "Saturn"]
    money = evaluate(PACK, [FIRST], "money", True)
    assert [f.rule.rule_id for f in money.findings] == ["KP-AFB-4.865.MONEY-GOOD"]
    career = evaluate(PACK, [FIRST], "career", True)
    assert career.conclusion == "supportive"


def test_backward_motion_withholds_the_promise():
    back = KpChart(FIRST.longitude, FIRST.speed | {"Jupiter": -0.1}, FIRST.cusps)
    money = evaluate(PACK, [back], "money", True)
    assert (money.conclusion, money.findings[0].rule.rule_id) == (
        "cautionary", "KP-AFB-3.317.MONEY-RETROGRADE")
    assert evaluate(PACK, [FIRST, back], "money", True).abstention_reason == "birth_time_too_uncertain"


def test_each_system_gives_the_same_answer_alone():
    birth = BirthInput(date(1990, 1, 1), time(12), "exact", None, None, 17.38, 78.46, "Asia/Kolkata")
    together = predict(birth, AS_OF, True)
    for system, read in READERS.items():
        alone = read(Request(birth, AS_OF, True))
        assert alone.chart == together["systems"][system]["chart"]
        for prediction in together["predictions"]:
            listed = next(s for s in prediction["systems"] if s["system"] == system)
            assert alone.results[prediction["topic"]].conclusion == listed["conclusion"]


def test_shared_windows_overlap_only_systems_behind_the_outcome():
    def window(start, end, days=0):
        return {"start": start, "end": end, "date_uncertainty_days": days}
    timing = {"parashari": [window("2027-01-01", "2027-06-01")],
              "kp": [window("2027-03-01", "2027-09-01", 4), window("2028-01-01", "2028-02-01")], "prashna": []}
    agree = {"parashari": "supportive", "kp": "supportive", "prashna": "abstained"}
    assert shared_windows("supportive", agree, timing) == [
        window("2027-03-01", "2027-06-01", 4) | {"systems": ["parashari", "kp"]}]
    assert shared_windows("mixed", agree | {"kp": "cautionary"}, timing) == []


def test_movement_points_match_the_knowledge_base():
    table = json.loads((REPOSITORY / "knowledge-base/classical-library/data/reference-tables.json").read_text())
    ours = {p: {k: list(v) for k, v in rows.items()} for p, rows in ashtakavarga.BENEFIC_PLACES.items()}
    assert ours == table["ashtakavarga"]
    birth = Chart(dict.fromkeys(ours, 0.0), dict.fromkeys(ours, 1.0), 0.0)
    totals = {p: sum(ashtakavarga.benefic_points(birth, p, s) for s in range(12)) for p in ours}
    assert totals == {"Sun": 48, "Moon": 49, "Mars": 39, "Mercury": 54, "Jupiter": 56, "Venus": 52, "Saturn": 39}


def test_movement_effect():
    bodies = tuple(ashtakavarga.BENEFIC_PLACES)
    birth = Chart(dict.fromkeys(bodies, 0.0), dict.fromkeys(bodies, 1.0), 0.0)
    now = Chart(dict.fromkeys(bodies, 305.0), dict.fromkeys(bodies, 1.0), 0.0)
    assert ashtakavarga.effect(birth, now, "Jupiter") == (7, "favourable", True)
    assert ashtakavarga.effect(birth, now, "Venus")[1] == "favourable"
