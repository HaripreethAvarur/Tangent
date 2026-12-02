"""The /friends endpoints: list, send a request, answer a request, remove a friend."""

from fastapi import APIRouter, Depends, HTTPException  # route group, dependencies, error answers

from app.friends.answer_friend_request import answer_friend_request, remove_friend  # accept, decline, unfriend
from app.friends.read_friends import read_friends, read_incoming_friend_requests  # lists with first names
from app.friends.send_friend_request import send_friend_request  # ask a connection to be friends
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.friend_shapes import (  # request and response shapes
    Friend, FriendRequestAnswer, FriendRequestCreate, FriendsOverviewResponse, FriendStatusResponse, IncomingFriendRequest,
)

friend_router = APIRouter()  # holds the friend routes


@friend_router.get("/friends")
def list_friends(user_id: int = Depends(current_user_id)) -> FriendsOverviewResponse:
    """My friends and the requests waiting for my answer."""
    return FriendsOverviewResponse(friends=[Friend(**friend) for friend in read_friends(user_id)],
                                   incoming_requests=[IncomingFriendRequest(**request) for request in read_incoming_friend_requests(user_id)])


@friend_router.post("/friends/requests")
def request_friendship(body: FriendRequestCreate, user_id: int = Depends(current_user_id)) -> FriendStatusResponse:
    """Ask someone I am connected with to be friends."""
    try:
        return FriendStatusResponse(status=send_friend_request(user_id, body.connection_id))
    except LookupError:  # not my connection
        raise HTTPException(status_code=404, detail="Connection not found") from None  # hide internal error details
    except ValueError as reason:  # already friends or already asked
        raise HTTPException(status_code=409, detail=str(reason)) from None  # hide internal error details


@friend_router.post("/friends/requests/{request_id}/answer")
def answer_request(request_id: int, body: FriendRequestAnswer, user_id: int = Depends(current_user_id)) -> FriendStatusResponse:
    """Accept or decline a friend request sent to me."""
    try:
        return FriendStatusResponse(status=answer_friend_request(user_id, request_id, body.answer == "accept"))
    except LookupError:
        raise HTTPException(status_code=404, detail="Friend request not found") from None  # hide internal error details


@friend_router.delete("/friends/{friendship_id}")
def unfriend(friendship_id: int, user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Remove a friend. The connection and chat stay."""
    try:
        remove_friend(user_id, friendship_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Friend not found") from None  # hide internal error details
    return {"removed": True}
