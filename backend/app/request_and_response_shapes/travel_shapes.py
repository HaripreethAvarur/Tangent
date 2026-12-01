"""Shapes of the data for the /travel endpoints."""

from pydantic import BaseModel, ConfigDict, Field  # Pydantic checks JSON against these shapes


class TravelSettings(BaseModel):
    travelling: bool  # "tell me which friends are in this city"
    visible_to_visiting_friends: bool  # "friends who visit my city may see I am here"


class CityReport(BaseModel):
    """Worked out on the phone from GPS; the GPS itself is never sent for travel."""

    model_config = ConfigDict(str_strip_whitespace=True)
    city: str = Field(min_length=1, max_length=80)
    region: str = Field(default="", max_length=80)  # state or province, may be empty
    country: str = Field(default="", max_length=60)


class FriendInCity(BaseModel):
    friendship_id: int
    connection_id: int  # the chat to open with this friend
    first_name: str


class FriendsHereResponse(BaseModel):
    city_label: str | None  # "Chicago, Illinois", or None before the phone reported a city
    friends: list[FriendInCity]  # empty unless I am travelling
