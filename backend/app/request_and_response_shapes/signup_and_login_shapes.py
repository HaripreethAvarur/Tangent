"""Shapes of the data going into and out of POST /signup and POST /login."""

import re  # regular expressions, for a simple email check

from pydantic import BaseModel, ConfigDict, Field  # Pydantic checks incoming JSON against these shapes

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")  # something@something.something, no spaces


def looks_like_an_email(email: str) -> bool:
    """A deliberately simple check; a real check would send a code to the address (roadmap v3)."""
    return EMAIL_PATTERN.match(email.strip()) is not None


class SignupRequest(BaseModel):
    """What the phone sends to create an account."""

    model_config = ConfigDict(str_strip_whitespace=True)  # trim spaces around every text field
    email: str = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)  # at least 8 characters
    first_name: str = Field(min_length=1, max_length=40)


class LoginRequest(BaseModel):
    """What the phone sends to log in."""

    email: str = Field(max_length=254)
    password: str = Field(max_length=128)


class LoginTokenResponse(BaseModel):
    """The token the phone keeps and sends with every later request."""

    token: str
