"""Saved readings. Each keeps the birth details and engine result it was made with, and never changes."""
import hashlib
import json
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.auth import AccountContext, get_current_account
from app.db.models import BirthProfile, Person, Reading
from app.db.session import get_db

router = APIRouter(prefix="/readings", tags=["readings"])


class TopicOutcome(BaseModel):
    topic: str
    outcome: str | None


class ReadingSummary(BaseModel):
    id: UUID
    person_id: UUID
    display_name: str
    created_at: datetime
    outcomes: list[TopicOutcome]


class ReadingRead(BaseModel):
    id: UUID
    person_id: UUID
    created_at: datetime
    birth: dict[str, Any]
    result: dict[str, Any]

    @classmethod
    def of(cls, reading: Reading) -> "ReadingRead":
        return cls(id=reading.id, person_id=reading.person_id, created_at=reading.created_at,
                   birth=reading.birth_snapshot, result=reading.result)


def save_reading(db: Session, person: Person, profile: BirthProfile,
                 result: dict[str, Any]) -> tuple[Reading, bool]:
    """Store the result, or return the identical reading already stored for this person."""
    snapshot = {
        "display_name": person.display_name,
        "birth_date": profile.birth_date.isoformat(),
        "local_birth_time": profile.local_birth_time.isoformat() if profile.local_birth_time else None,
        "time_precision": profile.time_precision,
        "time_uncertainty_minutes": profile.time_uncertainty_minutes,
        "dst_fold": profile.dst_fold,
        "place": {"label": profile.place_label, "latitude": profile.latitude,
                  "longitude": profile.longitude, "iana_timezone": profile.iana_timezone},
    }
    content = json.dumps([snapshot, result["result_hash"]], sort_keys=True, ensure_ascii=False)
    content_hash = hashlib.sha256(content.encode()).hexdigest()
    created = db.scalar(
        insert(Reading).values(
            id=uuid4(), workspace_id=person.workspace_id, person_id=person.id, birth_snapshot=snapshot,
            result=result, engine_version=result["versions"]["engine"], content_hash=content_hash)
        .on_conflict_do_nothing(constraint="uq_readings_person_content").returning(Reading.id))
    db.commit()
    reading = db.scalars(select(Reading).where(
        Reading.person_id == person.id, Reading.content_hash == content_hash)).one()
    return reading, created is not None


@router.get("", response_model=list[ReadingSummary])
def list_readings(account: AccountContext = Depends(get_current_account), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Reading.id, Reading.person_id, Reading.created_at, Reading.birth_snapshot["display_name"].astext,
               Reading.result["predictions"])
        .where(Reading.workspace_id == account.workspace.id).order_by(Reading.created_at.desc()).limit(100))
    return [ReadingSummary(id=id_, person_id=person_id, created_at=created_at, display_name=name,
                           outcomes=[TopicOutcome(topic=p["topic"], outcome=p["outcome"]) for p in predictions])
            for id_, person_id, created_at, name, predictions in rows]


@router.get("/{reading_id}", response_model=ReadingRead)
def read_reading(reading_id: UUID, account: AccountContext = Depends(get_current_account),
                 db: Session = Depends(get_db)):
    reading = db.scalar(select(Reading).where(
        Reading.id == reading_id, Reading.workspace_id == account.workspace.id))
    if reading is None:
        raise HTTPException(status_code=404, detail="Reading not found.")
    return ReadingRead.of(reading)
