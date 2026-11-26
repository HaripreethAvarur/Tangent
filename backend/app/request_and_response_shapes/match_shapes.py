"""Shapes of the data for GET /matches/pending."""

from pydantic import BaseModel  # Pydantic checks outgoing JSON against these shapes


class PendingMatch(BaseModel):
    """Everything a user may know about a match before both said yes. Nothing that identifies anyone."""

    id: int  # needed later to answer yes or no
    distance_bucket: str  # "within 50 m", "within 100 m" or "within 200 m"
    number_of_shared_tags: int  # how many, never which


class PendingMatchListResponse(BaseModel):
    """All my pending matches."""

    pending_matches: list[PendingMatch]
