"""GET /matches/pending: the phone asks every few seconds whether someone nearby was matched with me."""

from fastapi import APIRouter, Depends  # route group and dependencies

from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.matching.read_pending_matches import read_pending_matches  # the feature function
from app.request_and_response_shapes.match_shapes import PendingMatch, PendingMatchListResponse

match_router = APIRouter()  # holds the match routes


@match_router.get("/matches/pending")
def list_pending_matches(user_id: int = Depends(current_user_id)) -> PendingMatchListResponse:
    """My matches that are still waiting for my answer, without any identifying details."""
    pending_matches = [PendingMatch(**match) for match in read_pending_matches(user_id)]
    return PendingMatchListResponse(pending_matches=pending_matches)
