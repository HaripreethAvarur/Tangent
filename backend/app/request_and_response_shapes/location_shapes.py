"""Shapes of the data going into and out of POST /location."""

from pydantic import BaseModel, Field  # Pydantic checks incoming JSON against these shapes


class LocationRequest(BaseModel):
    """What the phone sends: who it is and where it is."""

    user_id: int = Field(gt=0)  # temporary until login exists in milestone 2
    latitude: float = Field(ge=-90, le=90)  # valid latitudes only
    longitude: float = Field(ge=-180, le=180)  # valid longitudes only


class LocationSavedResponse(BaseModel):
    """What the server answers after storing the position."""

    saved: bool  # always true when the request succeeded
