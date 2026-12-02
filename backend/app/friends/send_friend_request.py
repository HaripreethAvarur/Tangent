"""Sends a friend request to someone I am connected with."""

from datetime import datetime, UTC  # to stamp the request

from sqlalchemy import insert, update  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.friendship_table import friendships_table  # friend requests
from app.safety.blocks import blocked_user_ids  # blocked people cannot be asked
from app.friends.friendship_lookup import ACCEPTED, DECLINED, REQUESTED, friendship_between, other_person_in_connection


def send_friend_request(user_id: int, connection_id: int) -> str:
    """Ask the other person of this connection to be friends. Returns "request_sent" or "friends".
    If they already asked me, this accepts their request instead of creating a second one.
    Raises LookupError for a connection that is not mine, ValueError if a request already exists."""
    with database_engine.begin() as connection:  # check and write in one transaction
        other_user_id = other_person_in_connection(connection, user_id, connection_id)
        if other_user_id in blocked_user_ids(connection, user_id):
            raise LookupError("No such connection")  # blocked people cannot be asked
        existing = friendship_between(connection, user_id, other_user_id)
        if existing is not None and existing.status == ACCEPTED:
            raise ValueError("You are already friends")
        if existing is not None and existing.receiver_user_id == user_id and existing.status == REQUESTED:
            connection.execute(update(friendships_table).where(friendships_table.c.id == existing.id).values(status=ACCEPTED))
            return "friends"  # they asked first, so asking back means yes
        if existing is not None and existing.receiver_user_id == user_id and existing.status == DECLINED:
            connection.execute(update(friendships_table).where(friendships_table.c.id == existing.id).values(
                requester_user_id=user_id, receiver_user_id=other_user_id, status=REQUESTED))  # I changed my mind
            return "request_sent"
        if existing is not None:  # I asked before (waiting, or they quietly declined)
            raise ValueError("Friend request already sent")
        connection.execute(insert(friendships_table).values(
            requester_user_id=user_id, receiver_user_id=other_user_id, status=REQUESTED,
            created_at=datetime.now(UTC)))
    return "request_sent"
