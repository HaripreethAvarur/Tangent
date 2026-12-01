"""Shapes of the data for the /events endpoints."""

from datetime import datetime  # event end times

from pydantic import BaseModel, ConfigDict, Field  # Pydantic checks JSON against these shapes

from app.settings import EVENT_MAX_DAYS  # 7


class CreateEventRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)  # trim spaces around the name
    name: str = Field(min_length=3, max_length=60)  # for example "MHacks 2026"
    duration_days: int = Field(default=1, ge=1, le=EVENT_MAX_DAYS)  # 1 to 7 days


class JoinEventRequest(BaseModel):
    join_code: str = Field(min_length=4, max_length=12)  # spaces and dashes are allowed and ignored


class Event(BaseModel):
    """What attendees may know about an event. Never who else is there, only how many."""

    id: int
    name: str
    join_code: str  # so anyone inside can invite others
    ends_at: datetime
    attendee_count: int


class CurrentEventResponse(BaseModel):
    event: Event | None  # None means normal campus mode
