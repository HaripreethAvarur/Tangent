"""GET /matches/pending, POST /matches/{id}/answer and GET /matches/connected."""

from fastapi import APIRouter, Depends, HTTPException  # route group, dependencies, error answers

from app.consent.answer_match import answer_match  # records yes or no
from app.consent.expire_old_matches import expire_old_matches  # runs whenever matches are read
from app.consent.read_connected_matches import read_connected_matches  # revealed details
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.matching.read_pending_matches import read_pending_matches  # anonymous details
from app.request_and_response_shapes.match_shapes import (  # request and response shapes
    AnswerRequest, ConnectedMatch, ConnectedMatchListResponse,
    MatchStatusResponse, PendingMatch, PendingMatchListResponse,
)

match_router = APIRouter()  # holds the match routes


@match_router.get("/matches/pending")
def list_pending_matches(user_id: int = Depends(current_user_id)) -> PendingMatchListResponse:
    """My matches that are still waiting for my answer, without any identifying details."""
    expire_old_matches()  # tidy up first so expired ones are not shown
    pending_matches = [PendingMatch(**match) for match in read_pending_matches(user_id)]
    return PendingMatchListResponse(pending_matches=pending_matches)


@match_router.post("/matches/{match_id}/answer")
def answer_a_match(
    match_id: int, answer_request: AnswerRequest, user_id: int = Depends(current_user_id)
) -> MatchStatusResponse:
    """Say yes or no to one of my matches and get its new status."""
    try:
        new_status = answer_match(user_id, match_id, answer_request.answer)
    except LookupError:  # not found, or someone else's match
        raise HTTPException(status_code=404, detail="Match not found") from None  # hide internal error details
    except ValueError as reason:  # already answered, connected, declined or expired
        raise HTTPException(status_code=409, detail=str(reason)) from None  # hide internal error details
    return MatchStatusResponse(status=new_status)


@match_router.get("/matches/connected")
def list_connected_matches(user_id: int = Depends(current_user_id)) -> ConnectedMatchListResponse:
    """People who said yes to me while I said yes to them: first name and shared tags."""
    expire_old_matches()  # keeps the rule "run whenever matches are read"
    connected_matches = [ConnectedMatch(**match) for match in read_connected_matches(user_id)]
    return ConnectedMatchListResponse(connected_matches=connected_matches)
