"""Collects everything the phone checks every few seconds into one answer, so it makes one request instead of four."""

from sqlalchemy import func, or_, select  # query building blocks

from app.chat.read_marks import unread_counts  # unread badges
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.friendship_table import friendships_table  # friend requests
from app.database.tables.match_table import matches_table  # matches
from app.events.current_event import current_event_ids, describe_event  # my event
from app.friends.friendship_lookup import REQUESTED  # state name
from app.matching.read_pending_matches import read_pending_matches  # anonymous buzzes
from app.safety.blocks import blocked_user_ids  # blocked connections are hidden
from tangent_core.match_status import CONNECTED  # state name


def read_updates(user_id: int) -> dict:
    """{pending_matches, connection_ids, unread_message_count, incoming_friend_request_count, event_name}.
    The phone compares connection_ids with what it has seen to spot a brand new connection (the reveal)."""
    pending_matches = read_pending_matches(user_id)  # already hides matches older than 2 minutes
    with database_engine.connect() as connection:  # read only, so frequent checks stay cheap
        blocked = blocked_user_ids(connection, user_id)
        connection_ids = [row.id for row in connection.execute(select(matches_table).where(
            matches_table.c.status == CONNECTED,
            or_(matches_table.c.first_user_id == user_id, matches_table.c.second_user_id == user_id)))
            if (row.second_user_id if row.first_user_id == user_id else row.first_user_id) not in blocked]
        unread_total = sum(unread_counts(connection, user_id, connection_ids).values()) if connection_ids else 0
        request_count = connection.execute(select(func.count()).select_from(friendships_table).where(
            friendships_table.c.receiver_user_id == user_id, friendships_table.c.status == REQUESTED)).scalar()
        event_id = current_event_ids(connection, [user_id])[user_id]
        event_name = describe_event(connection, event_id)["name"] if event_id is not None else None
    return {"pending_matches": pending_matches, "connection_ids": connection_ids, "unread_message_count": unread_total,
            "incoming_friend_request_count": request_count, "event_name": event_name}
