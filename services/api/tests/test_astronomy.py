import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import pytest

from app.domains.astronomy.birth_time import SAMPLE_STEP, birth_window
from app.domains.astronomy.chart import Chart, nakshatra_of, navamsa_of, sign_of
from app.domains.astronomy.ephemeris import (
    UnsupportedDate, geocentric_latitude, krishnamurti_ayanamsha, sky_at)
from app.domains.astronomy.vimshottari import ORDER, sub_periods

REFERENCE = json.loads((Path(__file__).parent / "fixtures/reference_charts.json").read_text())


def arcseconds(a, b):
    return abs((a - b + 180) % 360 - 180) * 3600


@pytest.mark.parametrize("case", REFERENCE["charts"], ids=lambda c: c["utc"][:10])
def test_positions_match_independent_software(case):
    sky = sky_at((datetime.fromisoformat(case["utc"]),), case["latitude"], case["longitude"])
    for body, expected in case["bodies"].items():
        assert arcseconds(sky.longitude[body][0], expected) < 3, body
    assert arcseconds(sky.ascendant[0], case["ascendant"]) < 10


@pytest.mark.parametrize("case", REFERENCE["charts"], ids=lambda c: c["utc"][:10])
def test_kp_cusps_match_independent_software(case):
    sky = sky_at((datetime.fromisoformat(case["utc"]),), geocentric_latitude(case["latitude"]),
                 case["longitude"], krishnamurti_ayanamsha)
    assert max(arcseconds(ours, theirs) for ours, theirs in zip(sky.cusps[:, 0], case["kp_cusps"])) < 10


def test_dates_outside_the_ephemeris_are_refused():
    with pytest.raises(UnsupportedDate):
        sky_at((datetime(1850, 1, 1, tzinfo=timezone.utc),), 0, 0)


def test_boundaries_belong_to_the_next_division():
    assert (sign_of(29.9999999), sign_of(30.0), sign_of(359.9999)) == (0, 1, 11)
    assert nakshatra_of(40.0) == (3, 1)
    assert nakshatra_of(359.9999) == (26, 4)


@pytest.mark.parametrize("sign,first", [(0, 0), (1, 9), (2, 6), (3, 3), (4, 0), (7, 3), (11, 3)])
def test_navamsa_starts_as_the_source_says(sign, first):
    # Brihat Jataka I.6: Aries, Capricorn, Libra and Cancer begin the four groups.
    assert navamsa_of(sign * 30 + 0.01) == first
    assert navamsa_of(sign * 30 + 29.99) == (first + 8) % 12


def chart(**longitudes):
    bodies = {b: 0.0 for b in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")}
    return Chart(bodies | longitudes, dict.fromkeys(bodies, 1.0), 0.0)


def test_dignity_and_combustion():
    c = chart(Sun=5, Moon=35, Mars=280, Mercury=340, Jupiter=100, Venus=16, Saturn=5)
    assert [c.dignity(p) for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Saturn")] == [
        "exalted", "exalted", "exalted", "debilitated", "exalted", "debilitated"]
    assert c.is_combust("Saturn") and not c.is_combust("Venus") and not c.is_combust("Sun")


def test_moon_and_mercury_change_nature():
    assert "Moon" in chart(Sun=0, Moon=200, Mercury=60).malefics()
    waxing = chart(Sun=0, Moon=100, Mercury=60, Mars=90, Saturn=90)
    assert waxing.benefics() == {"Moon", "Mercury", "Jupiter", "Venus"}
    assert "Mercury" in chart(Sun=0, Moon=100, Mercury=10).malefics()


def test_life_periods():
    birth = datetime(2000, 1, 1, tzinfo=timezone.utc)
    periods = sub_periods(0.0, birth, 365.25)
    assert (periods[0].main, periods[0].sub, periods[0].start) == ("Ketu", "Ketu", birth)
    assert len(periods) == 81 and sum(y for _, y in ORDER) == 120
    assert abs(periods[-1].end - birth - timedelta(days=120 * 365.25)) < timedelta(seconds=1)
    assert all(abs(a.end - b.start) < timedelta(seconds=1) for a, b in zip(periods, periods[1:]))
    # Halfway through Bharani, half of Venus's 20 years has passed.
    half = sub_periods(20.0, birth, 365.25)[0]
    assert half.main == "Venus"
    assert abs(birth - half.start - timedelta(days=10 * 365.25)) < timedelta(seconds=1)


def test_unknown_time_covers_the_whole_day_and_states_no_time():
    window = birth_window(date(1990, 1, 1), None, "Asia/Kolkata", None, 0)
    assert window.stated is None
    assert window.samples[0] == datetime(1989, 12, 31, 18, 30, tzinfo=timezone.utc)
    assert window.samples[-1] == datetime(1990, 1, 1, 18, 30, tzinfo=timezone.utc)
    assert all(b - a <= SAMPLE_STEP for a, b in zip(window.samples, window.samples[1:]))


def test_unknown_time_on_a_short_clock_change_day():
    window = birth_window(date(2024, 3, 10), None, "America/New_York", None, 0)
    assert window.samples[-1] - window.samples[0] == timedelta(hours=23)


def test_indian_wartime_clock_is_used():
    window = birth_window(date(1943, 6, 1), time(12), "Asia/Kolkata", None, 0)
    assert window.stated == datetime(1943, 6, 1, 5, 30, tzinfo=timezone.utc)
