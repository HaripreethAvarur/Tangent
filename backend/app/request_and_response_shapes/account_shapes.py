"""Shapes of the data for the /account endpoints."""

from pydantic import BaseModel, Field  # Pydantic checks JSON against these shapes


class DeleteAccountRequest(BaseModel):
    """Email and password again, so a borrowed or stolen phone cannot delete someone's account."""

    email: str = Field(max_length=254)
    password: str = Field(max_length=128)
