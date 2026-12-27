import pytest
from pydantic import ValidationError

from app.schemas.birth_profile import BirthPlace, BirthProfileCreate


PLACE = BirthPlace(label="Hyderabad, India", latitude=17.385, longitude=78.4867, iana_timezone="Asia/Kolkata")


def test_unknown_birth_time_is_preserved_as_unknown() -> None:
    profile = BirthProfileCreate(display_name="Test", birth_date="1990-01-01", time_precision="unknown", place=PLACE)
    assert profile.local_birth_time is None


def test_unknown_time_cannot_be_silently_replaced() -> None:
    with pytest.raises(ValidationError):
        BirthProfileCreate(display_name="Test", birth_date="1990-01-01", local_birth_time="12:00", time_precision="unknown", place=PLACE)


def test_approximate_time_requires_uncertainty() -> None:
    with pytest.raises(ValidationError):
        BirthProfileCreate(display_name="Test", birth_date="1990-01-01", local_birth_time="08:00", time_precision="approximate", place=PLACE)
