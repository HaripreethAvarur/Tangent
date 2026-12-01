"""Shape of GET /updates."""

from pydantic import BaseModel  # Pydantic checks JSON against these shapes

from app.request_and_response_shapes.match_shapes import PendingMatch  # anonymous buzz details


class UpdatesResponse(BaseModel):
    """Everything the phone checks every few seconds, in one answer."""

    pending_matches: list[PendingMatch]  # buzzes waiting for my answer
    connection_ids: list[int]  # ids of all my connections; a new id means a new reveal
    unread_message_count: int  # total for the Chats tab badge
    incoming_friend_request_count: int  # for the Friends badge
    event_name: str | None  # the event I am in, or None for campus mode
