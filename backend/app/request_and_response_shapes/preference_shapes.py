"""Shape of the data for GET and PUT /preferences."""

from pydantic import BaseModel, Field, field_validator  # Pydantic checks JSON against these shapes

from app.settings import NEARBY_RADIUS_METERS, WIDE_RADIUS_METERS  # the two distance choices


class MatchingPreferences(BaseModel):
    radius_meters: float  # NEARBY_RADIUS_METERS (campus) or WIDE_RADIUS_METERS (neighbourhood)
    quiet_hours_enabled: bool
    quiet_start_minute: int = Field(ge=0, lt=24 * 60)  # minutes after local midnight
    quiet_end_minute: int = Field(ge=0, lt=24 * 60)
    utc_offset_minutes: int = Field(ge=-12 * 60, le=14 * 60)  # the phone's time zone

    @field_validator("radius_meters")
    @classmethod
    def must_be_a_choice(cls, radius_meters: float) -> float:
        """Only the two offered distances, so nobody can widen their search to a whole city."""
        if radius_meters not in (NEARBY_RADIUS_METERS, WIDE_RADIUS_METERS):
            raise ValueError(f"choose {NEARBY_RADIUS_METERS:g} or {WIDE_RADIUS_METERS:g}")
        return radius_meters
