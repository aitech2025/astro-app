from datetime import date, time
from enum import StrEnum
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class TimePrecision(StrEnum):
    EXACT = "exact"
    ROUNDED = "rounded"
    APPROXIMATE = "approximate"
    UNKNOWN = "unknown"


class BirthPlace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str = Field(min_length=2, max_length=160)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    iana_timezone: str = Field(min_length=3, max_length=64)

    @field_validator("iana_timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("Use a valid IANA timezone identifier.") from exc
        return value


class BirthProfileCreate(BaseModel):
    """Validated birth details. Unknown time is represented as null, never noon."""

    model_config = ConfigDict(extra="forbid")

    display_name: str = Field(min_length=1, max_length=100)
    birth_date: date
    local_birth_time: time | None = None
    time_precision: TimePrecision
    time_uncertainty_minutes: int | None = Field(default=None, ge=0, le=720)
    dst_fold: int | None = Field(default=None, ge=0, le=1)
    place: BirthPlace

    @model_validator(mode="after")
    def validate_time_precision(self) -> "BirthProfileCreate":
        if self.time_precision == TimePrecision.UNKNOWN and self.local_birth_time is not None:
            raise ValueError("Birth time must be omitted when precision is unknown.")
        if self.time_precision != TimePrecision.UNKNOWN and self.local_birth_time is None:
            raise ValueError("Provide a local birth time or mark its precision as unknown.")
        if self.time_precision == TimePrecision.APPROXIMATE and self.time_uncertainty_minutes is None:
            raise ValueError("Approximate birth time requires an uncertainty in minutes.")
        if self.time_precision in (TimePrecision.EXACT, TimePrecision.ROUNDED) and self.time_uncertainty_minutes is not None:
            raise ValueError("Uncertainty is only accepted for approximate birth times.")
        if self.time_precision == TimePrecision.UNKNOWN and self.dst_fold is not None:
            raise ValueError("DST fold is not applicable when birth time is unknown.")
        return self


Relationship = Literal["self", "family", "friend", "other"]


class BirthProfileSave(BirthProfileCreate):
    """Birth details to keep, with whose they are."""

    relationship: Relationship


class BirthProfileRead(BaseModel):
    id: str
    person_id: str
    display_name: str
    relationship: str | None
    birth_date: date
    local_birth_time: time | None
    time_precision: TimePrecision
    time_uncertainty_minutes: int | None
    dst_fold: int | None
    place: BirthPlace
    created_at: str
    updated_at: str


class BirthProfileUpdate(BirthProfileSave):
    """Full replacement of the editable birth-profile fields."""
