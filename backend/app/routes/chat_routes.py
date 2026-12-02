"""GET /chat/{match_id}/messages?after_id=0 and POST /chat/{match_id}/messages."""

from fastapi import APIRouter, Depends, HTTPException, Query  # route group, dependencies, errors, query values

from app.chat.read_messages import read_messages  # newer than after_id
from app.chat.send_message import send_message  # store one message
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.safety.rate_limit import require_allowance  # stops message flooding
from app.settings import CHAT_MESSAGES_PER_MINUTE  # 30
from app.request_and_response_shapes.chat_shapes import ChatMessage, ChatMessageListResponse, SendMessageRequest

chat_router = APIRouter()  # holds the chat routes


def chat_error(reason: Exception) -> HTTPException:
    """Turn a chat access problem into the right HTTP answer."""
    if isinstance(reason, LookupError):  # no such match, or not mine
        return HTTPException(status_code=404, detail="Chat not found")
    return HTTPException(status_code=409, detail=str(reason))  # mine but not connected: same code as the match routes


@chat_router.get("/chat/{match_id}/messages")
def get_messages(match_id: int, after_id: int = Query(default=0, ge=0),
                 user_id: int = Depends(current_user_id)) -> ChatMessageListResponse:
    """Messages newer than after_id. The phone asks every 3 seconds with the newest id it has."""
    try:
        messages = read_messages(user_id, match_id, after_id)
    except (LookupError, PermissionError) as reason:
        raise chat_error(reason) from None  # hide internal error details
    return ChatMessageListResponse(messages=[ChatMessage(**message) for message in messages])


@chat_router.post("/chat/{match_id}/messages")
def post_message(match_id: int, message_request: SendMessageRequest,
                 user_id: int = Depends(current_user_id)) -> ChatMessage:
    """Send one message and get it back with its id and time. At most 30 per minute per person."""
    require_allowance(f"chat:{user_id}", CHAT_MESSAGES_PER_MINUTE, 60)
    try:
        return ChatMessage(**send_message(user_id, match_id, message_request.text))
    except (LookupError, PermissionError) as reason:
        raise chat_error(reason) from None  # hide internal error details
