"""Place search and a prediction preview. Nothing here is stored or logged."""
from datetime import date, datetime, time, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.core.auth import AccountContext, get_current_account
from app.core.config import settings
from app.domains.astronomy.birth_time import BirthTimeError
from app.domains.astronomy.ephemeris import UnsupportedDate
from app.domains.interpretation.engine import BirthInput, UnsupportedPlace, predict
from app.domains.places.search import search_places
from app.schemas.birth_profile import BirthPlace, BirthProfileCreate

router = APIRouter(tags=["predictions"])


class PlaceRead(BirthPlace):
    id: int


class PredictionPreview(BaseModel):
    display_name: str
    result: dict[str, Any]


def check_adult(birth_date: date, today: date) -> None:
    birthday_passed = (today.month, today.day) >= (birth_date.month, birth_date.day)
    if today.year - birth_date.year - (not birthday_passed) < 18:
        raise HTTPException(status_code=422, detail="Astro is for people aged 18 or over.")


@router.get("/places", response_model=list[PlaceRead])
def find_places(q: str = Query(min_length=2, max_length=100),
                _: AccountContext = Depends(get_current_account)) -> list[PlaceRead]:
    return [PlaceRead(id=p.id, label=p.label, latitude=p.latitude, longitude=p.longitude,
                      iana_timezone=p.iana_timezone) for p in search_places(q)]


@router.post("/predictions/preview", response_model=PredictionPreview)
def preview_prediction(payload: BirthProfileCreate,
                       _: AccountContext = Depends(get_current_account)) -> PredictionPreview:
    today = datetime.now(timezone.utc).date()
    check_adult(payload.birth_date, today)
    birth = BirthInput(
        payload.birth_date, payload.local_birth_time, payload.time_precision.value,
        payload.time_uncertainty_minutes, payload.dst_fold, payload.place.latitude,
        payload.place.longitude, payload.place.iana_timezone)
    try:
        result = predict(birth, datetime.combine(today, time(0), timezone.utc), settings.allow_draft_rules)
    except (BirthTimeError, UnsupportedDate, UnsupportedPlace) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return PredictionPreview(display_name=payload.display_name, result=result)
