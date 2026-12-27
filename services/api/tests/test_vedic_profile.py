"""The Vedic profile, against independent software and the rules for uncertain birth times.

tests/fixtures/profile_reference.json holds output for invented births. Positions, ascendant and midheaven
come from Swiss Ephemeris; the rest from PyJHora, whose sunrise uses the Sun's centre. Neither is part of the app.
"""
import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import pytest

from app.domains.astronomy.chart import SIGNS, Chart
from app.domains.astronomy.ephemeris import PLANETS, saturn_signs, sky_at
from app.domains.interpretation.systems.base import BirthInput
from app.domains.profile import yogas
from app.domains.profile.dashas import UnknownPeriod, _chara_years, current, expand
from app.domains.profile.moment import LunarMonth, Moment
from app.domains.profile.extras import lal_kitab_periods
from app.domains.profile.moving import NeedsBirthTime, transits, year_chart
from app.domains.profile.panchanga import karana_of, lunar_month
from app.domains.profile.profile import build_profile, config_hash, without_drafts
from app.domains.profile.report import render
from app.domains.profile.strength import sight
from app.domains.profile.tables import GHATAK, KARANAS, MONTHS, TITHIS, YOGAS
from app.domains.profile.vargas import CHARTS, varga_of

REFERENCE = json.loads((Path(__file__).parent / "fixtures" / "profile_reference.json").read_text())
HYDERABAD = (17.38, 78.46, "Asia/Kolkata")


def profile(day, at, place=HYDERABAD, precision=None, minutes=None, drafts=True):
    precision = precision or ("unknown" if at is None else "exact")
    return build_profile(BirthInput(day, at, precision, minutes, None, *place), "Hyderabad, Telangana, India", drafts)


@pytest.fixture(scope="module")
def exact():
    return profile(date(1990, 1, 1), time(12))


@pytest.fixture(scope="module")
def unknown():
    return profile(date(1990, 1, 1), None)


@pytest.fixture(scope="module", params=REFERENCE, ids=lambda r: r["date"])
def pair(request):
    r = request.param
    place = (r["latitude"], r["longitude"], r["timezone"])
    return r, profile(date.fromisoformat(r["date"]), time.fromisoformat(r["time"]), place)


def apart(a, b):
    return abs((a - b + 180) % 360 - 180)


def test_positions_match_swiss_ephemeris(pair):
    expected, got = pair
    for p in got["planets"][:7]:
        longitude, latitude, speed = expected["positions"][p["name"]]
        assert apart(p["longitude"], longitude) < 0.002 and abs(p["latitude"] - latitude) < 0.002
        assert abs(p["speed"] - speed) < 0.002
    assert apart(got["ascendant"]["longitude"], expected["ascendant"]) < 0.006
    assert apart(got["bhava_chalit"][9]["middle"], expected["midheaven"]) < 0.006


def test_divisional_charts_match(pair):
    expected, got = pair
    for chart in got["divisional_charts"]:
        # D2 is left out: the reference program uses another scheme for it.
        if chart["chart"] in expected["charts"]:
            signs = [chart["ascendant"]["sign"], *(p["sign"] for p in chart["planets"][:7])]
            assert signs == expected["charts"][chart["chart"]], chart["chart"]


def test_panchanga_matches(pair):
    expected, got = pair
    p = got["panchanga"]
    number = expected["tithi"]
    assert (p["paksha"], p["tithi_number"]) == (("Shukla", number) if number <= 15 else ("Krishna", number - 15))
    if number % 15:
        assert p["tithi"] == TITHIS[(number - 1) % 15]
    assert p["nitya_yoga"] == YOGAS[expected["nitya_yoga"] - 1]
    fixed = {1: "Kimstughna", 58: "Shakuni", 59: "Chatushpada", 60: "Naga"}
    assert p["karana"] == fixed.get(expected["karana"], KARANAS[(expected["karana"] - 2) % 7])
    assert [MONTHS.index(p["lunar_month"]["amanta"]) + 1, p["lunar_month"]["extra_month"]] == expected["lunar_month"]
    sunrise = datetime.fromisoformat(p["sunrise"])
    # The upper edge appears one to three minutes before the centre.
    lead = expected["sunrise_hours"] * 60 - (sunrise.hour * 60 + sunrise.minute + sunrise.second / 60)
    assert 0 < lead < 6


def test_points_arudhas_and_first_period_match(pair):
    expected, got = pair
    # The Moon and Venus are left out: Brihat Jataka, used here, and Parashara differ on four of their places.
    points = got["ashtakavarga"]["bhinnashtakavarga"]
    assert {p: points[p] for p in expected["ashtakavarga"]} == expected["ashtakavarga"]
    arudhas = {str(a["house"]): a["sign"] for a in got["advanced"]["arudhas"]}
    assert expected["arudhas"].items() <= arudhas.items()
    first, (lord, start) = got["dashas"]["vimshottari"]["periods"][0], expected["first_dasha"]
    assert first["planet"] == lord
    assert abs(date.fromisoformat(first["start"]) - date.fromisoformat(start)) <= timedelta(days=5)


def test_divisional_parts_of_a_sign():
    # First and second hora of an odd sign, then of an even sign.
    assert [varga_of(x, 2)[0] for x in (1, 16, 31, 46)] == [4, 3, 3, 4]
    assert varga_of(4.999, 30)[0] == 0 and varga_of(5.0, 30)[0] == 10
    for number, *_ in CHARTS:
        assert all(0 <= varga_of(x / 7, number)[1] < 30 for x in range(0, 2520, 11))


def test_karana_runs_through_the_month():
    names = [karana_of(half * 6 + 1) for half in range(60)]
    assert names[:3] == ["Kimstughna", "Bava", "Balava"]
    assert names[56:] == ["Vishti", "Shakuni", "Chatushpada", "Naga"]


@pytest.mark.parametrize("day, month, extra, shaka", [
    (date(2001, 10, 1), "Ashwina", True, 1923), (date(2004, 7, 25), "Shravana", True, 1926),
    (date(1991, 3, 10), "Phalguna", False, 1912), (date(1991, 3, 25), "Chaitra", False, 1913)])
def test_extra_months_and_new_year(day, month, extra, shaka):
    found = profile(day, time(12))["panchanga"]["lunar_month"]
    assert (found["amanta"], found["extra_month"], found["shaka_year"]) == (month, extra, shaka)


def test_a_birth_before_sunrise_belongs_to_the_day_before():
    before, after = (profile(date(1990, 1, 1), t)["panchanga"] for t in (time(5), time(8)))
    assert (before["vara_english"], before["born_by"]) == ("Sunday", "Night")
    assert (after["vara_english"], after["born_by"]) == ("Monday", "Day")


def test_the_weekday_holds_across_the_date_line():
    # Tonga lies east of the line but keeps the date of the west. 5 May 1995 was a Friday.
    found = profile(date(1995, 5, 5), time(8), place=(-21.14, -175.2, "Pacific/Tongatapu"))["panchanga"]
    assert found["vara_english"] == "Friday" and found["sunrise"].startswith("1995-05-05")


def test_far_northern_summer_has_no_weekday():
    found = profile(date(1990, 6, 21), time(1), place=(65.9, 25.0, "Europe/Helsinki"))
    assert found["panchanga"]["vara"] is None and found["shadbala"][0]["total"] is None
    assert "no_sunrise" in [w["code"] for w in found["reliability"]["warnings"]]


def test_dashas_are_continuous_and_nest(exact):
    section = exact["dashas"]["vimshottari"]
    mains = section["periods"]
    assert sum(p["years"] for p in mains) == 120
    assert all(a["end"] == b["start"] for a, b in zip(mains, mains[1:]))
    path = []
    for level in ("Mahadasha", "Antardasha", "Pratyantardasha", "Sookshma", "Prana"):
        periods = expand(section, path)
        assert len(periods) == 9 and periods[0]["level"] == level
        assert not path or periods[0]["planet"] == path[-1]
        path.append(periods[3]["planet"])
    for bad in (path, ["Pluto"]):
        with pytest.raises(UnknownPeriod):
            expand(section, bad)
    running = current(section, datetime(2026, 12, 27, tzinfo=timezone.utc))
    assert len(running) == 5 and all(p["start"] <= "2026-12-27" <= p["end"] for p in running)


def test_the_balance_is_what_remains_at_birth(exact):
    section = exact["dashas"]["vimshottari"]
    balance = section["balance"]
    left = date.fromisoformat(balance["end"]) - date(1990, 1, 1)
    assert abs(left.days - balance["total_years"] * 365.25) <= 1


def test_shadbala_adds_up_and_house_rows_agree(exact):
    for row in exact["shadbala"]:
        parts = sum(row[k] for k in ("sthana", "dig", "kala", "cheshta", "naisargika", "drik", "war"))
        assert row["total"] == pytest.approx(parts) and row["rupas"] == pytest.approx(parts / 60)
        assert all(0 <= row[k] <= 60 for k in ("dig", "naisargika"))
    assert sum(exact["ashtakavarga"]["sarvashtakavarga"]) == 337
    for house in exact["houses"]:
        assert [p["name"] for p in exact["planets"] if p["house"] == house["house"]] == house["planets"]


def test_the_suns_declination_strength_is_doubled_then_counted_as_motion(exact):
    sun, moon = exact["shadbala"][:2]
    assert sun["parts"]["kala"]["ayana"] == pytest.approx(2 * sun["cheshta"])
    assert 0 <= moon["parts"]["kala"]["ayana"] <= 61


def test_a_retrograde_planet_opposite_the_sun_moves_strongest(exact):
    # Jupiter was a few days past opposition; Saturn was close to the Sun.
    strong = {row["planet"]: row["cheshta"] for row in exact["shadbala"]}
    assert strong["Jupiter"] > 55 and strong["Saturn"] < 10


def test_full_aspects_reach_sixty():
    assert [sight(p, gap) for p, gap in (("Sun", 180), ("Mars", 90), ("Mars", 210), ("Jupiter", 120),
                                         ("Jupiter", 240), ("Saturn", 60), ("Saturn", 270))] == [60] * 7


def test_degrees_are_cut_not_rounded():
    from app.domains.profile.profile import _degrees
    assert _degrees(29.99999) == {"degree": 29, "minute": 59, "second": 59}


# Uncertain birth times

def test_unknown_time_invents_nothing(unknown):
    text = json.dumps(unknown)
    assert "T12:00" not in text and unknown["birth"]["time"] is None and unknown["birth"]["utc"] is None
    identity = unknown["identity"]
    assert identity["ascendant_sign"] is None and identity["sun_sign"] == "Sagittarius"
    assert unknown["reliability"]["status"] == "incomplete"
    assert set(unknown["reliability"]["depends_on_birth_time"]["identity.ascendant_sign"]) == set(SIGNS)
    assert all(h["sign"] is None and h["planets"] is None for h in unknown["houses"])
    assert all(p["house"] is None and p["longitude"] is None and p["degree"] is None for p in unknown["planets"])
    assert all(c["ascendant"]["sign"] is None for c in unknown["divisional_charts"])
    assert all(row["total"] is None for row in unknown["shadbala"])
    assert unknown["dashas"]["vimshottari"].get("periods") is None


@pytest.mark.parametrize("hour", range(0, 24, 3))
def test_what_is_kept_for_an_unknown_time_is_true_at_every_hour(unknown, hour):
    def check(kept, real, path=""):
        if isinstance(kept, dict):
            for key in kept:
                check(kept[key], real[key], f"{path}.{key}")
        elif isinstance(kept, list) and kept and isinstance(kept[0], dict):
            if len(kept) == len(real):
                for one, other in zip(kept, real):
                    check(one, other, path)
        elif kept is not None and kept != "depends_on_birth_time":
            assert kept == real, path

    real = profile(date(1990, 1, 1), time(hour, 7))
    for section in ("identity", "panchanga", "planets", "conditions", "houses", "divisional_charts", "shadbala",
                    "ashtakavarga", "yogas", "traditional", "compatibility"):
        check(unknown[section], real[section], section)


def test_an_approximate_time_keeps_only_what_holds():
    found = profile(date(1990, 1, 1), time(12), precision="approximate", minutes=90)
    assert found["identity"]["ascendant_sign"] is None and found["identity"]["moon_sign"] == "Aquarius"
    assert found["reliability"]["depends_on_birth_time"]["identity.ascendant_sign"] == ["Aquarius", "Pisces", "Aries"]
    # The Moon changed star within that range, so even the first life period is open.
    assert found["dashas"]["vimshottari"]["possible_first_lords"] == ["Mars", "Rahu"]


def test_an_approximate_time_gives_dates_with_their_spread():
    section = profile(date(1990, 1, 1), time(18), precision="approximate", minutes=60)["dashas"]["vimshottari"]
    assert section["periods"] and section["date_uncertainty_days"] > 100
    running = current(section, datetime(2026, 12, 27, tzinfo=timezone.utc))
    assert 0 < len(running) < 5


def test_an_exact_time_says_what_a_few_minutes_would_change(exact):
    changes = exact["reliability"]["changes_if_time_is_off_by"]
    assert set(changes["1"]) <= set(changes["5"]) <= set(changes["15"])
    assert "divisional_charts.D60.ascendant" in changes["5"]


def test_old_births_and_unlisted_places_are_flagged():
    found = profile(date(1950, 1, 1), time(12), place=(20.0, 75.0, "Asia/Kolkata"))
    assert "old_timezone" in [w["code"] for w in found["reliability"]["warnings"]]
    assert found["birth"]["place"]["verified"] is False and found["birth"]["place"]["city"] is None


# Repeatable, and nothing unapproved

def test_the_same_input_gives_the_same_profile(exact):
    again = profile(date(1990, 1, 1), time(12))
    assert again == exact and len(exact["output_hash"]) == 64
    assert profile(date(1990, 1, 1), time(12, 1))["input_hash"] != exact["input_hash"]


def test_unapproved_rules_stay_off(exact):
    closed = profile(date(1990, 1, 1), time(12), drafts=False)
    for section in ("yogas", "traditional"):
        assert closed[section] == {"status": "awaiting_approval", "findings": None}
        assert without_drafts(exact)[section] == closed[section]
    assert closed["compatibility"]["manglik"] is None is without_drafts(exact)["compatibility"]["manglik"]
    assert config_hash(True) != config_hash(False)


def test_every_yoga_shows_its_rule_and_source(exact):
    for y in exact["yogas"]["findings"]:
        assert y["rule"] and y["source"] and y["exceptions"]
        assert bool(y["evidence"]) == (y["status"] in ("present", "cancelled")), y["id"]
    assert exact["traditional"]["findings"]["withheld"] == ["gemstone"]


def moment(ascendant="Aries", **signs):
    """Planets at 15 degrees of a sign. Those not named sit in Gemini."""
    at = {p: SIGNS.index(signs.get(p, "Gemini")) * 30 + 15.0 for p in (*PLANETS, "Rahu", "Ketu")}
    now = datetime(2000, 1, 1, tzinfo=timezone.utc)
    chart = Chart(at, dict.fromkeys(at, 1.0), SIGNS.index(ascendant) * 30 + 15.0)
    return Moment(now, chart, dict.fromkeys(at, 0.0), 0.0, 24.0, 23.4, None, LunarMonth(now, now, 0.0, 30.0))


@pytest.mark.parametrize("sign, years, signs", [
    # One planet in each sign and both signs dual, so the longer count wins whatever the planets' degrees.
    ("Scorpio", 10, {"Mars": "Virgo", "Ketu": "Gemini"}), ("Scorpio", 10, {"Mars": "Gemini", "Ketu": "Virgo"}),
    # Company beats a longer count, and a fixed sign beats a movable one.
    ("Scorpio", 7, {"Mars": "Virgo", "Ketu": "Gemini", "Sun": "Gemini"}),
    ("Scorpio", 3, {"Mars": "Libra", "Ketu": "Aquarius"}),
])
def test_scorpio_counts_to_its_stronger_lord(sign, years, signs):
    apart_from_lords = dict.fromkeys((*PLANETS, "Rahu"), "Pisces")
    assert _chara_years(moment(**(apart_from_lords | signs)), SIGNS.index(sign)) == years


def status(rule, m):
    return next(r["status"] for r in yogas.find_yogas(m) if r["name"] == rule)


@pytest.mark.parametrize("rule, expected, signs", [
    ("hamsa", "present", {"Jupiter": "Cancer"}), ("hamsa", "absent", {"Jupiter": "Pisces"}),
    ("shasha", "present", {"Saturn": "Capricorn"}), ("ruchaka", "present", {"Mars": "Capricorn"}),
    ("budha_aditya", "absent", {"Mercury": "Cancer"}),
    ("parivartana", "present", {"Mars": "Taurus", "Venus": "Aries"}),
    ("manglik", "cancelled", {"Mars": "Capricorn", "Moon": "Aries", "Venus": "Aries", "ascendant": "Libra"}),
    ("manglik", "present", {"Mars": "Libra", "Jupiter": "Taurus"}),
    ("kala_sarpa", "present", {"Rahu": "Aries", "Ketu": "Libra"}),
    ("kala_sarpa", "absent", {"Rahu": "Aries", "Ketu": "Libra", "Moon": "Scorpio"}),
    ("guru_chandal", "present", {}), ("guru_chandal", "absent", {"Rahu": "Leo"}),
    ("sunapha", "present", {"Moon": "Taurus"}), ("anapha", "present", {"Moon": "Cancer"}),
    ("durudhura", "present", {"Moon": "Cancer", "Mars": "Leo"}),
    ("kemadruma", "cancelled", {}), ("kemadruma", "present", {"Moon": "Aquarius"}),
    ("kemadruma", "cancelled", {"Moon": "Aquarius", "Mars": "Aries"}),
    ("dharma_karma_adhipati", "present", {"Jupiter": "Libra", "Saturn": "Libra"}),
    ("dharma_karma_adhipati", "absent", {}),
    ("nadi", "needs_partner", {}),
])
def test_yoga_rules(rule, expected, signs):
    assert status(rule, moment(**signs)) == expected


def test_a_month_without_a_sign_change_is_extra():
    m = moment()
    same = Moment(**{**{k: getattr(m, k) for k in m.__dataclass_fields__},
                     "month": LunarMonth(m.instant, m.instant, 1.0, 29.0)})
    assert lunar_month(same)["extra_month"] and not lunar_month(m)["extra_month"]



def test_saturn_changes_sign_when_found():
    entries = saturn_signs()
    for at, sign in entries[1 :: len(entries) // 12]:
        x = sky_at((at - timedelta(minutes=30), at + timedelta(minutes=30)), 0.0, 0.0).longitude["Saturn"]
        assert int(x[0] // 30) != sign and int(x[1] // 30) == sign


def test_sade_sati_follows_saturn_around_the_moon(exact, unknown):
    # Moon in Aquarius: Saturn passes Capricorn, Aquarius and Pisces, then Taurus and Virgo.
    assert exact["identity"]["moon_sign"] == "Aquarius"
    found = exact["saturn_periods"]["periods"]
    assert {(p["phase"], p["saturn_sign"]) for p in found} == {
        ("Rising", "Capricorn"), ("Peak", "Aquarius"), ("Setting", "Pisces"), (None, "Taurus"), (None, "Virgo")}
    assert all(p["end"] is None or p["start"] < p["end"] for p in found)
    assert not unknown["saturn_periods"]["available"] and unknown["saturn_periods"]["periods"] is None


def test_yogini_periods_run_in_order_and_fill_their_parents(exact, unknown):
    periods = exact["dashas"]["yogini"]["periods"]
    assert [p["years"] for p in periods[:8]] == [(periods[0]["years"] - 1 + n) % 8 + 1 for n in range(8)]
    assert all(a["end"] == b["start"] for a, b in zip(periods, periods[1:]))
    for p in (*periods, *exact["dashas"]["chara"]["periods"]):
        inside = p["sub_periods"]
        assert (inside[0]["start"], inside[-1]["end"]) == (p["start"], p["end"])
    assert not unknown["dashas"]["yogini"]["available"]


def test_house_strength_adds_up_and_needs_a_birth_time(exact, unknown):
    totals = {s["planet"]: s["total"] for s in exact["shadbala"]}
    for b, h in zip(exact["bhava_bala"], exact["houses"]):
        assert b["total"] == pytest.approx(sum(b[k] for k in ("lord", "direction", "aspect", "occupants", "rising")))
        assert 0 <= b["direction"] <= 60 and b["lord"] in [pytest.approx(t) for t in totals.values()] and h["sign"]
    assert all(b["total"] is None for b in unknown["bhava_bala"])


def test_detailed_ashtakavarga_adds_up_to_the_points(exact):
    points = exact["ashtakavarga"]
    for planet, given in points["prastarashtakavarga"].items():
        assert [sum(column) for column in zip(*given.values())] == points["bhinnashtakavarga"][planet]


def test_kp_keeps_its_own_section(exact, unknown):
    kp = exact["kp"]
    assert kp["settings"]["ayanamsha"] == "krishnamurti" and len(kp["cusps"]) == 12 and len(kp["planets"]) == 9
    # Its zodiac offset is smaller, so its positions are slightly further on.
    assert 0 < kp["planets"][0]["longitude"] - exact["planets"][0]["longitude"] < 0.2
    assert unknown["kp"] == {"available": False, "reason": "birth_time_needed"}


def test_the_yearly_chart_starts_when_the_sun_returns(exact, unknown):
    year = year_chart(exact, 2026)
    at = datetime.fromisoformat(year["start"])
    assert at.date() in (date(2025, 12, 31), date(2026, 1, 1), date(2026, 1, 2)) and year["completed_age"] == 36
    returned = sky_at((at,), 0.0, 0.0).longitude["Sun"][0]
    assert apart(returned, exact["planets"][0]["longitude"]) < 0.0001
    # Thirty-six years bring the muntha back to the ascendant.
    assert year["muntha"]["sign"] == exact["ascendant"]["sign"]
    dasha = year["mudda_dasha"]
    assert (dasha[0]["start"], dasha[-1]["end"]) == (year["start"][:10], year["end"][:10]) and len(dasha) == 9
    assert year_chart(exact, 1990)["ascendant"]["sign"] == exact["ascendant"]["sign"]
    with pytest.raises(NeedsBirthTime):
        year_chart(unknown, 2026)
    for bad in (1989, 2052):
        with pytest.raises(ValueError):
            year_chart(exact, bad)


def test_transits_at_birth_repeat_the_birth_chart(exact, unknown):
    at = datetime.fromisoformat(exact["birth"]["utc"])
    for now, then in zip(transits(exact, at)["planets"], exact["planets"]):
        assert (now["name"], now["sign"], now["house"]) == (then["name"], then["sign"], then["house"])
    assert all(p["house"] is None for p in transits(unknown, at)["planets"])


def test_lal_kitab_round_is_35_years_even_from_a_leap_day():
    periods = lal_kitab_periods(date(1992, 2, 29))
    assert (periods[0]["start"], periods[9]["start"]) == ("1992-02-29", "2027-03-01")
    assert all(a["end"] == b["start"] for a, b in zip(periods, periods[1:]))


def test_new_draft_sections_are_hidden_with_the_rest(exact):
    assert exact["lal_kitab"]["findings"] and exact["traditional"]["findings"]["unfavourable"] in GHATAK
    assert without_drafts(exact)["lal_kitab"]["findings"] is None
    # Profiles saved by engine 0.1 have no such section.
    old = {k: v for k, v in exact.items() if k != "lal_kitab"}
    assert without_drafts(old)["lal_kitab"]["findings"] is None


def test_reports_read_well(exact, unknown):
    at = datetime(2026, 12, 27, tzinfo=timezone.utc)
    full, partial = render("Sample", exact, at), render("Sample", unknown, at)
    assert "Traditional" in full and "not scientific facts" in full and "Mahadasha" in full
    assert "None" not in partial.split("## Yogas")[0] and "No birth time was given" in partial
