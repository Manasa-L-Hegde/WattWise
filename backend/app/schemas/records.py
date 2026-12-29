from datetime import datetime
from pydantic import BaseModel, Field

class RecordCreate(BaseModel):
    timestamp: datetime
    consumption_kwh: float = Field(ge=0)
    appliance: str | None = Field(default=None, max_length=100)
    source: str = "manual"

class RecordUpdate(BaseModel):
    timestamp: datetime | None = None
    consumption_kwh: float | None = Field(default=None, ge=0)
    appliance: str | None = Field(default=None, max_length=100)
