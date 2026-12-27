"""The birth details that every calculation starts from."""
from dataclasses import dataclass
from datetime import date, time

ROUNDED_TIME_MARGIN_MINUTES = 15
MAX_LATITUDE = 66.0


class UnsupportedPlace(ValueError):
    pass


def check_place(latitude: float) -> None:
    if abs(latitude) > MAX_LATITUDE:
        raise UnsupportedPlace("Birthplaces inside the polar circles are not supported yet.")


@dataclass(frozen=True)
class BirthInput:
    birth_date: date
    local_birth_time: time | None
    time_precision: str
    time_uncertainty_minutes: int | None
    dst_fold: int | None
    latitude: float
    longitude: float
    iana_timezone: str

    @property
    def margin_minutes(self) -> int:
        return {"rounded": ROUNDED_TIME_MARGIN_MINUTES,
                "approximate": self.time_uncertainty_minutes or 0}.get(self.time_precision, 0)
