"""GET /updates: the one request the phone makes every few seconds."""

from fastapi import APIRouter, Depends  # route group and dependencies

from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.match_shapes import PendingMatch  # anonymous buzz details
from app.request_and_response_shapes.updates_shapes import UpdatesResponse  # the answer shape
from app.updates.read_updates import read_updates  # collects everything

updates_router = APIRouter()  # holds the route


@updates_router.get("/updates")
def get_updates(user_id: int = Depends(current_user_id)) -> UpdatesResponse:
    """Buzzes, connections, unread messages, friend requests and my event, all at once."""
    updates = read_updates(user_id)
    updates["pending_matches"] = [PendingMatch(**match) for match in updates["pending_matches"]]
    return UpdatesResponse(**updates)
