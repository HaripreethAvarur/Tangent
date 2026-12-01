"""Reads my friends and my friend requests, with first names only."""

from sqlalchemy import Connection, or_, select  # query building blocks

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.friendship_table import friendships_table  # friend requests
from app.database.tables.user_table import users_table  # first names
from app.friends.friendship_lookup import ACCEPTED, REQUESTED  # states
from app.friends.latest_connection import latest_connection_ids  # the chat to open


def friend_user_ids(connection: Connection, user_id: int) -> dict[int, int]:
    """{other_user_id: friendship_id} for every accepted friend. Used by travel mode too."""
    rows = connection.execute(select(friendships_table).where(friendships_table.c.status == ACCEPTED, or_(
        friendships_table.c.requester_user_id == user_id, friendships_table.c.receiver_user_id == user_id)))
    return {(row.receiver_user_id if row.requester_user_id == user_id else row.requester_user_id): row.id for row in rows}


def read_friends(user_id: int) -> list[dict]:
    """[{friendship_id, connection_id, first_name}] for every accepted friend, alphabetical."""
    with database_engine.connect() as connection:
        friends = friend_user_ids(connection, user_id)
        name_rows = connection.execute(select(users_table.c.id, users_table.c.first_name).where(users_table.c.id.in_(friends)))
        chats = latest_connection_ids(connection, user_id, list(friends))
        named = [{"friendship_id": friends[row.id], "connection_id": chats[row.id], "first_name": row.first_name} for row in name_rows]
    return sorted(named, key=lambda friend: friend["first_name"].lower())


def read_incoming_friend_requests(user_id: int) -> list[dict]:
    """[{request_id, first_name}] for requests waiting for my answer, newest first."""
    with database_engine.connect() as connection:
        rows = connection.execute(
            select(friendships_table.c.id, users_table.c.first_name)
            .join(users_table, users_table.c.id == friendships_table.c.requester_user_id)
            .where(friendships_table.c.receiver_user_id == user_id, friendships_table.c.status == REQUESTED)
            .order_by(friendships_table.c.id.desc()))
        return [{"request_id": row.id, "first_name": row.first_name} for row in rows]
