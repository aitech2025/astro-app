"""Checks on birth details, and the step from birth details to an engine result."""
from datetime import date, datetime, time, timezone
from typing import Any

from fastapi import HTTPException

from app.core.config import settings
from app.db.models import BirthProfile
from app.domains.astronomy.birth import BirthInput, UnsupportedPlace, check_place
from app.domains.astronomy.birth_time import BirthTimeError, pinned_zone, resolve_local
from app.domains.astronomy.ephemeris import UnsupportedDate, check_year
from app.domains.interpretation.engine import predict
from app.domains.profile.moving import planets_on
from app.domains.profile.profile import build_profile
from app.schemas.birth_profile import BirthProfileCreate


def check_adult(birth_date: date, today: date) -> None:
    birthday_passed = (today.month, today.day) >= (birth_date.month, birth_date.day)
    if today.year - birth_date.year - (not birthday_passed) < 18:
        raise HTTPException(status_code=422, detail="Astro is for people aged 18 or over.")


def check_birth(payload: BirthProfileCreate) -> None:
    """Refuse details that could never give a reading, before they are saved."""
    check_adult(payload.birth_date, _today())
    try:
        check_year(payload.birth_date.year)
        check_place(payload.place.latitude)
        pinned_zone(payload.place.iana_timezone)
    except (BirthTimeError, UnsupportedDate, UnsupportedPlace) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def resolve_instant(payload: BirthProfileCreate) -> datetime | None:
    if payload.local_birth_time is None:
        return None
    local = datetime.combine(payload.birth_date, payload.local_birth_time)
    try:
        return resolve_local(local, pinned_zone(payload.place.iana_timezone), payload.dst_fold)
    except BirthTimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def birth_input(profile: BirthProfile) -> BirthInput:
    return BirthInput(profile.birth_date, profile.local_birth_time, profile.time_precision,
                      profile.time_uncertainty_minutes, profile.dst_fold, profile.latitude,
                      profile.longitude, profile.iana_timezone)


def birth_snapshot(profile: BirthProfile) -> dict[str, Any]:
    """The details a saved result was made from, without the person's name."""
    return {
        "birth_date": profile.birth_date.isoformat(),
        "local_birth_time": profile.local_birth_time.isoformat() if profile.local_birth_time else None,
        "time_precision": profile.time_precision,
        "time_uncertainty_minutes": profile.time_uncertainty_minutes,
        "dst_fold": profile.dst_fold,
        "place": {"label": profile.place_label, "latitude": profile.latitude,
                  "longitude": profile.longitude, "iana_timezone": profile.iana_timezone},
    }


def preview(payload: BirthProfileCreate) -> dict[str, Any]:
    """A prediction from details that are not saved."""
    birth = BirthInput(
        payload.birth_date, payload.local_birth_time, payload.time_precision.value,
        payload.time_uncertainty_minutes, payload.dst_fold, payload.place.latitude,
        payload.place.longitude, payload.place.iana_timezone)
    return predict_today(_calculate(birth, payload.place.label))


def predict_today(profile: dict[str, Any]) -> dict[str, Any]:
    """Run the prediction engine on a calculated profile, as of the start of today."""
    as_of = datetime.combine(_today(), time(0), timezone.utc)
    return predict(profile, planets_on(as_of), as_of, settings.allow_draft_rules)


def calculate_vedic_profile(profile: BirthProfile) -> dict[str, Any]:
    return _calculate(birth_input(profile), profile.place_label)


def _calculate(birth: BirthInput, place_label: str) -> dict[str, Any]:
    check_adult(birth.birth_date, _today())
    try:
        return build_profile(birth, place_label, settings.allow_draft_rules)
    except (BirthTimeError, UnsupportedDate, UnsupportedPlace) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def _today() -> date:
    return datetime.now(timezone.utc).date()
