"""Shapes of the data for the /matches endpoints."""

from typing import Literal  # restricts a text field to a few exact values

from pydantic import BaseModel  # Pydantic checks JSON against these shapes

from app.request_and_response_shapes.chat_shapes import ChatMessage  # the chat preview line


class PendingMatch(BaseModel):
    """Everything a user may know about a match before both said yes. Nothing that identifies anyone."""

    id: int  # needed to answer yes or no
    distance_bucket: str  # "within 50 m", "within 100 m" or "within 200 m"
    number_of_shared_tags: int  # how many, never which
    matched_by: str  # "interests" (shared tags) or "answers" (what both wrote); never the content


class PendingMatchListResponse(BaseModel):
    pending_matches: list[PendingMatch]  # all my pending matches


class AnswerRequest(BaseModel):
    answer: Literal["yes", "no"]  # anything else is rejected with 422


class MatchStatusResponse(BaseModel):
    status: str  # pending, connected or declined after my answer


class ConnectedMatch(BaseModel):
    """Revealed only after both people said yes."""

    id: int
    other_first_name: str  # first name only, never email or location
    shared_tags: list[str]  # the interests both people have
    friend_status: str  # none, request_sent, request_received or friends: decides the friend button
    last_message: ChatMessage | None  # newest chat message, for the preview line; None before anyone writes
    unread_count: int  # messages from them I have not opened yet, for the badge
    why_you_might_click: str | None  # one line from the AI judge, when one was used; None otherwise


class ConnectedMatchListResponse(BaseModel):
    connected_matches: list[ConnectedMatch]  # newest first
