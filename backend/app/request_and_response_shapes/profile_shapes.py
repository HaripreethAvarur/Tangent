"""Shapes of the data for GET /interest-tags, GET /profile and PUT /profile."""

from pydantic import BaseModel, ConfigDict, Field  # Pydantic checks incoming JSON against these shapes


class InterestTagListResponse(BaseModel):
    """Every tag a user may pick."""

    interest_tags: list[str]


class ProfileResponse(BaseModel):
    """A user's own profile. Only ever sent to that same user."""

    first_name: str
    email: str
    interest_tags: list[str]


class ProfileUpdateRequest(BaseModel):
    """What the phone sends to change the name and tags."""

    model_config = ConfigDict(str_strip_whitespace=True)  # trim spaces around every text field
    first_name: str = Field(min_length=1, max_length=40)
    interest_tags: list[str] = Field(max_length=20)  # there are only 20 tags in total
