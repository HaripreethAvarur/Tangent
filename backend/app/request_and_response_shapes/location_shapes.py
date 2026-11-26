"""Shapes of the data going into and out of POST /location."""

from pydantic import BaseModel, Field  # Pydantic checks incoming JSON against these shapes


class LocationRequest(BaseModel):
    """What the phone sends: where it is. Who it is comes from the login token."""

    latitude: float = Field(ge=-90, le=90)  # valid latitudes only
    longitude: float = Field(ge=-180, le=180)  # valid longitudes only


class LocationSavedResponse(BaseModel):
    """What the server answers after storing the position."""

    saved: bool  # always true when the request succeeded
