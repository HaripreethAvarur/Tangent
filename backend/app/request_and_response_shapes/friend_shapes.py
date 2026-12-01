"""Shapes of the data for the /friends endpoints."""

from typing import Literal  # restricts a text field to a few exact values

from pydantic import BaseModel  # Pydantic checks JSON against these shapes


class FriendRequestCreate(BaseModel):
    connection_id: int  # the connected match with the person I want to befriend


class FriendRequestAnswer(BaseModel):
    answer: Literal["accept", "decline"]


class FriendStatusResponse(BaseModel):
    status: str  # request_sent, friends or declined


class Friend(BaseModel):
    friendship_id: int  # used to remove the friend
    connection_id: int  # the chat to open with this friend
    first_name: str


class IncomingFriendRequest(BaseModel):
    request_id: int  # used to accept or decline
    first_name: str


class FriendsOverviewResponse(BaseModel):
    """Everything the Friends screen needs in one request."""

    friends: list[Friend]  # alphabetical
    incoming_requests: list[IncomingFriendRequest]  # newest first
