from datetime import datetime, timezone
from uuid import UUID
from zoneinfo import ZoneInfo
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import AccountContext, get_current_account
from app.db.models import BirthProfile, Person
from app.db.session import get_db
from app.schemas.birth_profile import BirthPlace, BirthProfileCreate, BirthProfileRead, BirthProfileUpdate

router = APIRouter(prefix="/birth-profiles", tags=["birth profiles"])

def _resolve_birth_instant(payload: BirthProfileCreate) -> datetime | None:
    if payload.local_birth_time is None:
        return None
    local = datetime.combine(payload.birth_date, payload.local_birth_time)
    zone = ZoneInfo(payload.place.iana_timezone)
    candidates = [local.replace(tzinfo=zone, fold=fold) for fold in (0, 1)]
    valid = [candidate for candidate in candidates if candidate.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) == local]
    offsets = {candidate.utcoffset() for candidate in valid}
    if not valid:
        raise HTTPException(status_code=422, detail="This local birth time does not exist because of a daylight-saving clock change.")
    if len(offsets) > 1:
        if payload.dst_fold is None:
            raise HTTPException(status_code=422, detail="This local time occurs twice. Select the first or second occurrence.")
        chosen = next(candidate for candidate in valid if candidate.fold == payload.dst_fold)
    else:
        if payload.dst_fold is not None:
            raise HTTPException(status_code=422, detail="DST occurrence selection is only needed for an ambiguous local time.")
        chosen = valid[0]
    return chosen.astimezone(timezone.utc)

def _serialize(person: Person, profile: BirthProfile) -> BirthProfileRead:
    return BirthProfileRead(
        id=str(profile.id), person_id=str(person.id), display_name=person.display_name,
        birth_date=profile.birth_date, local_birth_time=profile.local_birth_time,
        time_precision=profile.time_precision, time_uncertainty_minutes=profile.time_uncertainty_minutes,
        dst_fold=profile.dst_fold,
        place=BirthPlace(label=profile.place_label, latitude=profile.latitude, longitude=profile.longitude, iana_timezone=profile.iana_timezone),
        created_at=profile.created_at.isoformat(), updated_at=profile.updated_at.isoformat(),
    )

@router.get("", response_model=list[BirthProfileRead])
def list_birth_profiles(account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Person, BirthProfile).join(BirthProfile, BirthProfile.person_id == Person.id)
        .where(Person.workspace_id == account.workspace.id, BirthProfile.workspace_id == account.workspace.id, Person.archived_at.is_(None))
        .order_by(Person.created_at.desc())
    ).all()
    return [_serialize(person, profile) for person, profile in rows]

@router.post("", response_model=BirthProfileRead, status_code=status.HTTP_201_CREATED)
def create_birth_profile(payload: BirthProfileCreate, account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    instant = _resolve_birth_instant(payload)
    person = Person(workspace_id=account.workspace.id, created_by=account.user.id, display_name=payload.display_name, relationship_label="self")
    db.add(person)
    db.flush()
    profile = BirthProfile(
        workspace_id=account.workspace.id, person_id=person.id, birth_date=payload.birth_date,
        local_birth_time=payload.local_birth_time, time_precision=payload.time_precision.value,
        time_uncertainty_minutes=payload.time_uncertainty_minutes, dst_fold=payload.dst_fold,
        place_label=payload.place.label, latitude=payload.place.latitude, longitude=payload.place.longitude,
        iana_timezone=payload.place.iana_timezone, utc_instant=instant,
        input_provenance={"source": "consumer_input", "timezone_resolution": "validated"},
    )
    db.add(profile)
    db.commit()
    db.refresh(person)
    db.refresh(profile)
    return _serialize(person, profile)

@router.patch("/{profile_id}", response_model=BirthProfileRead)
def update_birth_profile(profile_id: UUID, payload: BirthProfileUpdate, account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    row = db.execute(
        select(Person, BirthProfile).join(BirthProfile, BirthProfile.person_id == Person.id)
        .where(BirthProfile.id == profile_id, BirthProfile.workspace_id == account.workspace.id, Person.workspace_id == account.workspace.id)
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Birth profile not found.")
    person, profile = row
    instant = _resolve_birth_instant(payload)
    person.display_name = payload.display_name
    profile.birth_date = payload.birth_date
    profile.local_birth_time = payload.local_birth_time
    profile.time_precision = payload.time_precision.value
    profile.time_uncertainty_minutes = payload.time_uncertainty_minutes
    profile.dst_fold = payload.dst_fold
    profile.place_label = payload.place.label
    profile.latitude = payload.place.latitude
    profile.longitude = payload.place.longitude
    profile.iana_timezone = payload.place.iana_timezone
    profile.utc_instant = instant
    profile.input_provenance = {"source": "consumer_input", "timezone_resolution": "validated"}
    db.commit()
    db.refresh(person)
    db.refresh(profile)
    return _serialize(person, profile)
