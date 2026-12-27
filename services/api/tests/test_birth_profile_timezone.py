from datetime import date, time
import pytest
from fastapi import HTTPException
from app.api.routes.birth_profiles import _resolve_birth_instant
from app.schemas.birth_profile import BirthPlace, BirthProfileCreate

def payload(zone: str, day: date, local: time, fold: int | None = None) -> BirthProfileCreate:
    return BirthProfileCreate(
        display_name="Test", birth_date=day, local_birth_time=local,
        time_precision="exact", dst_fold=fold,
        place=BirthPlace(label="Test place", latitude=0, longitude=0, iana_timezone=zone),
    )

def test_resolves_normal_local_birth_time_to_utc():
    result = _resolve_birth_instant(payload("Asia/Kolkata", date(1990, 1, 1), time(12, 0)))
    assert result.isoformat() == "1990-01-01T06:30:00+00:00"

def test_rejects_nonexistent_dst_local_time():
    with pytest.raises(HTTPException) as exc:
        _resolve_birth_instant(payload("America/New_York", date(2024, 3, 10), time(2, 30)))
    assert exc.value.status_code == 422

def test_requires_fold_for_ambiguous_dst_local_time():
    with pytest.raises(HTTPException) as exc:
        _resolve_birth_instant(payload("America/New_York", date(2024, 11, 3), time(1, 30)))
    assert exc.value.status_code == 422

def test_resolves_both_ambiguous_dst_occurrences():
    first = _resolve_birth_instant(payload("America/New_York", date(2024, 11, 3), time(1, 30), 0))
    second = _resolve_birth_instant(payload("America/New_York", date(2024, 11, 3), time(1, 30), 1))
    assert (second - first).total_seconds() == 3600

def test_unknown_time_remains_null():
    value = BirthProfileCreate(
        display_name="Test", birth_date=date(1990, 1, 1), time_precision="unknown",
        place=BirthPlace(label="Hyderabad", latitude=17.385, longitude=78.4867, iana_timezone="Asia/Kolkata"),
    )
    assert _resolve_birth_instant(value) is None
