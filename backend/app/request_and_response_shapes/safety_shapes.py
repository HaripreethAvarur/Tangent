"""Shapes of the data for the /safety endpoints."""

from typing import Literal  # restricts a text field to a few exact values

from pydantic import BaseModel, ConfigDict, Field  # Pydantic checks JSON against these shapes


class BlockRequest(BaseModel):
    connection_id: int  # the connection with the person to block


class ReportRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    connection_id: int
    reason: Literal["harassment", "inappropriate messages", "fake profile", "spam", "felt unsafe", "other"]
    details: str = Field(default="", max_length=500)  # optional


class BlockedPerson(BaseModel):
    block_id: int  # used to unblock
    first_name: str


class SafetyOverviewResponse(BaseModel):
    blocked: list[BlockedPerson]  # people I blocked
    report_reasons: list[str]  # the reasons the app offers
