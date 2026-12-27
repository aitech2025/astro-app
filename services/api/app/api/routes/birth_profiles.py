from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.birth_input import check_birth, predict_today, resolve_instant
from app.api.routes.readings import ReadingRead, save_reading
from app.api.routes.vedic_profiles import VedicProfileRead, VedicProfileSummary, save_vedic_profile
from app.core.auth import AccountContext, get_current_account
from app.db.models import BirthProfile, Person, VedicProfile, Workspace
from app.db.session import get_db
from app.schemas.birth_profile import BirthPlace, BirthProfileRead, BirthProfileSave, BirthProfileUpdate

router = APIRouter(prefix="/birth-profiles", tags=["birth profiles"])

def _owned(db: Session, account: AccountContext, profile_id: UUID) -> tuple[Person, BirthProfile]:
    row = db.execute(
        select(Person, BirthProfile).join(BirthProfile, BirthProfile.person_id == Person.id)
        .where(BirthProfile.id == profile_id, BirthProfile.workspace_id == account.workspace.id,
               Person.workspace_id == account.workspace.id, Person.archived_at.is_(None))
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Birth profile not found.")
    return row

def _check_only_self(db: Session, account: AccountContext, payload: BirthProfileSave, person_id: UUID | None = None) -> None:
    """One profile per account can be the account holder's own. The lock stops two saves racing."""
    if payload.relationship != "self":
        return
    db.execute(select(Workspace.id).where(Workspace.id == account.workspace.id).with_for_update())
    taken = select(Person.id).where(
        Person.workspace_id == account.workspace.id, Person.relationship_label == "self", Person.archived_at.is_(None))
    if person_id:
        # A profile saved as "self" before this rule stays editable.
        if person_id in db.scalars(taken).all():
            return
    if db.scalar(taken.limit(1)):
        raise HTTPException(status_code=409, detail="You already have a profile for yourself. Edit it, or choose who this one is for.")

def _serialize(person: Person, profile: BirthProfile) -> BirthProfileRead:
    return BirthProfileRead(
        id=str(profile.id), person_id=str(person.id), display_name=person.display_name, relationship=person.relationship_label,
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
def create_birth_profile(payload: BirthProfileSave, account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    check_birth(payload)
    instant = resolve_instant(payload)
    _check_only_self(db, account, payload)
    person = Person(workspace_id=account.workspace.id, created_by=account.user.id, display_name=payload.display_name, relationship_label=payload.relationship)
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
    person, profile = _owned(db, account, profile_id)
    check_birth(payload)
    instant = resolve_instant(payload)
    _check_only_self(db, account, payload, person.id)
    person.relationship_label = payload.relationship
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

@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_birth_profile(profile_id: UUID, account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    """Delete the person, their birth details and every saved reading and Vedic profile."""
    person, _ = _owned(db, account, profile_id)
    db.delete(person)
    db.commit()

@router.post("/{profile_id}/readings", response_model=ReadingRead, status_code=status.HTTP_201_CREATED)
def create_reading(profile_id: UUID, response: Response, account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    """Predict from the person's saved Vedic profile, and keep the reading. Asking again on the same day
    returns the same one."""
    person, profile = _owned(db, account, profile_id)
    saved, _ = save_vedic_profile(db, profile)
    result = predict_today(saved.result)
    result["calculation"]["vedic_profile_id"] = str(saved.id)
    reading, created = save_reading(db, person, profile, result)
    if not created:
        response.status_code = status.HTTP_200_OK
    return ReadingRead.of(reading)

@router.post("/{profile_id}/vedic-profile", response_model=VedicProfileRead, status_code=status.HTTP_201_CREATED)
def create_vedic_profile(profile_id: UUID, response: Response, account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    """The person's up-to-date Vedic profile. It is recalculated only if their birth details, or how Astro
    calculates, changed since it was last saved. Earlier versions are kept."""
    _, profile = _owned(db, account, profile_id)
    saved, created = save_vedic_profile(db, profile)
    if not created:
        response.status_code = status.HTTP_200_OK
    return VedicProfileRead.of(saved)

@router.get("/{profile_id}/vedic-profiles", response_model=list[VedicProfileSummary])
def list_vedic_profiles(profile_id: UUID, account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    """Every version saved for this person, newest first."""
    person, _ = _owned(db, account, profile_id)
    rows = db.execute(
        select(VedicProfile.id, VedicProfile.created_at, VedicProfile.engine_version, VedicProfile.birth_snapshot)
        .where(VedicProfile.workspace_id == account.workspace.id, VedicProfile.person_id == person.id)
        .order_by(VedicProfile.created_at.desc()))
    return [VedicProfileSummary(id=id_, created_at=created, engine_version=version, birth=birth) for id_, created, version, birth in rows]
