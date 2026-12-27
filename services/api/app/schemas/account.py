from uuid import UUID
from pydantic import BaseModel, ConfigDict

class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: str
    display_name: str | None
    preferred_locale: str
    timezone: str
