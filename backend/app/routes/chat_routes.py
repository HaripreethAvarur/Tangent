"""GET and POST /chat/{match_id}/messages: chat between the two people of a connected match."""

from typing import NoReturn  # marks a function that always raises

from fastapi import APIRouter, Depends, HTTPException, Query  # route group, dependencies, errors, ?after_id=

from app.chat.read_messages import read_messages  # messages newer than after_id
from app.chat.send_message import send_message  # store one message
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.chat_shapes import (  # request and response shapes
    ChatMessage, ChatMessageListResponse, SendMessageRequest,
)

chat_router = APIRouter()  # holds the chat routes


def raise_http_problem(problem: Exception) -> NoReturn:
    """Turn the chat access errors into the same answers the match routes give."""
    if isinstance(problem, LookupError):  # not found, or someone else's match
        raise HTTPException(status_code=404, detail="Match not found")
    raise HTTPException(status_code=409, detail=str(problem))  # mine, but not connected


@chat_router.get("/chat/{match_id}/messages")
def list_messages(
    match_id: int, after_id: int = Query(default=0, ge=0), user_id: int = Depends(current_user_id)
) -> ChatMessageListResponse:
    """Messages in this chat newer than after_id (0 means from the start), oldest first."""
    try:
        messages = [ChatMessage(**message) for message in read_messages(user_id, match_id, after_id)]
    except (LookupError, ValueError) as problem:
        raise_http_problem(problem)
    return ChatMessageListResponse(messages=messages)


@chat_router.post("/chat/{match_id}/messages")
def post_message(
    match_id: int, message_request: SendMessageRequest, user_id: int = Depends(current_user_id)
) -> ChatMessage:
    """Send one message and get it back as saved, with its id."""
    try:
        return ChatMessage(**send_message(user_id, match_id, message_request.text))
    except (LookupError, ValueError) as problem:
        raise_http_problem(problem)
    # v4 (roadmap): WebSocket chat instead of the phone asking every 3 seconds.
