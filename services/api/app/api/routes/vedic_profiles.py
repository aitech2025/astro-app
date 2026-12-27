"""Saved Vedic profiles. Each version keeps the birth details and settings it was made with, and never changes."""
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.api.birth_input import birth_input, birth_snapshot, calculate_vedic_profile
from app.core.auth import AccountContext, get_current_account
from app.core.config import settings
from app.db.models import BirthProfile, VedicProfile
from app.db.session import get_db
from app.domains.profile.dashas import UnknownPeriod, current, expand
from app.domains.profile.moving import transits, year_chart
from app.domains.profile.profile import config_hash, for_consumer, input_hash, without_drafts

router = APIRouter(prefix="/vedic-profiles", tags=["vedic profiles"])


class Period(BaseModel):
    level: str
    planet: str
    start: str | None
    end: str | None


class VedicProfileSummary(BaseModel):
    id: UUID
    created_at: datetime
    engine_version: str
    birth: dict[str, Any]


class VedicProfileRead(BaseModel):
    id: UUID
    person_id: UUID
    created_at: datetime
    birth: dict[str, Any]
    result: dict[str, Any]
    # Worked out when asked, because it changes with the date and the saved profile does not.
    current_periods: list[Period]

    @classmethod
    def of(cls, saved: VedicProfile) -> "VedicProfileRead":
        return cls(id=saved.id, person_id=saved.person_id, created_at=saved.created_at, birth=saved.birth_snapshot,
                   result=for_consumer(saved.result if settings.allow_draft_rules else without_drafts(saved.result)),
                   current_periods=current(saved.result["dashas"]["vimshottari"], datetime.now(timezone.utc)))


def save_vedic_profile(db: Session, profile: BirthProfile) -> tuple[VedicProfile, bool]:
    """Return the version for these birth details and settings, calculating it if there is none yet."""
    hashes = {"input_hash": input_hash(birth_input(profile), profile.place_label),
              "config_hash": config_hash(settings.allow_draft_rules)}
    wanted = select(VedicProfile).where(
        VedicProfile.workspace_id == profile.workspace_id, VedicProfile.person_id == profile.person_id,
        VedicProfile.input_hash == hashes["input_hash"], VedicProfile.config_hash == hashes["config_hash"])
    if saved := db.scalar(wanted):
        return saved, False
    result = calculate_vedic_profile(profile)
    created = db.scalar(
        insert(VedicProfile).values(
            id=uuid4(), workspace_id=profile.workspace_id, person_id=profile.person_id,
            birth_snapshot=birth_snapshot(profile), result=result, engine_version=result["versions"]["engine"],
            output_hash=result["output_hash"], **hashes)
        .on_conflict_do_nothing(constraint="uq_vedic_profiles_person_inputs").returning(VedicProfile.id))
    db.commit()
    return db.scalars(wanted).one(), created is not None


def _owned(db: Session, account: AccountContext, saved_id: UUID) -> VedicProfile:
    saved = db.scalar(select(VedicProfile).where(
        VedicProfile.id == saved_id, VedicProfile.workspace_id == account.workspace.id))
    if saved is None:
        raise HTTPException(status_code=404, detail="Vedic profile not found.")
    return saved


@router.get("/{saved_id}", response_model=VedicProfileRead)
def read_vedic_profile(saved_id: UUID, account: AccountContext = Depends(get_current_account),
                       db: Session = Depends(get_db)):
    return VedicProfileRead.of(_owned(db, account, saved_id))


@router.get("/{saved_id}/dashas", response_model=list[Period])
def read_dashas(saved_id: UUID, path: str = Query("", max_length=60, examples=["Moon/Mercury"]),
                account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    """The nine Vimshottari periods inside a path such as Moon/Mercury, down to Prana."""
    saved = _owned(db, account, saved_id)
    try:
        return expand(saved.result["dashas"]["vimshottari"], [name for name in path.split("/") if name])
    except UnknownPeriod as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/{saved_id}/transits", response_model=dict[str, Any])
def read_transits(saved_id: UUID, account: AccountContext = Depends(get_current_account),
                  db: Session = Depends(get_db)):
    """Where the planets are now, counted from this birth chart. It changes with the date, so it is not saved."""
    return transits(_owned(db, account, saved_id).result, datetime.now(timezone.utc))


@router.get("/{saved_id}/years/{year}", response_model=dict[str, Any])
def read_year_chart(saved_id: UUID, year: int, account: AccountContext = Depends(get_current_account),
                    db: Session = Depends(get_db)):
    """The yearly chart (Varshaphal) for the birthday in this year."""
    try:
        return year_chart(_owned(db, account, saved_id).result, year)
    except ValueError as exc:  # No exact birth time, or a year outside the range.
        raise HTTPException(status_code=422, detail=str(exc)) from exc
