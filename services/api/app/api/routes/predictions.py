"""Place search and a prediction preview. Nothing here is stored or logged."""
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.api.birth_input import preview
from app.core.auth import AccountContext, get_current_account
from app.domains.places.search import search_places
from app.domains.interpretation.summary import for_consumer
from app.schemas.birth_profile import BirthPlace, BirthProfileCreate

router = APIRouter(tags=["predictions"])


class PlaceRead(BirthPlace):
    id: int


class PredictionPreview(BaseModel):
    display_name: str
    result: dict[str, Any]


@router.get("/places", response_model=list[PlaceRead])
def find_places(q: str = Query(min_length=2, max_length=100),
                _: AccountContext = Depends(get_current_account)) -> list[PlaceRead]:
    return [PlaceRead(id=p.id, label=p.label, latitude=p.latitude, longitude=p.longitude,
                      iana_timezone=p.iana_timezone) for p in search_places(q)]


@router.post("/predictions/preview", response_model=PredictionPreview)
def preview_prediction(payload: BirthProfileCreate,
                       _: AccountContext = Depends(get_current_account)) -> PredictionPreview:
    return PredictionPreview(display_name=payload.display_name, result=for_consumer(preview(payload)))
