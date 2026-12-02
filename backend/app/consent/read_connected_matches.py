"""Reads my connected matches. Only here, after both said yes, are first names and shared tags revealed."""

from sqlalchemy import and_, or_, select  # building blocks for the query

from app.chat.last_messages import last_message_by_chat  # preview line for each chat
from app.chat.read_marks import unread_counts  # unread badges
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.match_reason_table import match_reasons_table  # the AI judge's line
from app.database.tables.match_table import matches_table  # where matches live
from app.database.tables.user_table import users_table  # where first names live
from app.friends.friend_status import friend_status_with  # which friend button to show
from app.safety.blocks import blocked_user_ids  # blocked connections are hidden
from app.profile.read_profile import split_interest_tags  # "music,chess" to ["music", "chess"]
from tangent_core.match_status import CONNECTED  # state name


def read_connected_matches(user_id: int) -> list[dict]:
    """Return [{id, other_first_name, shared_tags, friend_status, last_message, unread_count}] for my connections, newest first."""
    other_user = users_table.alias("other_user")  # the users table again, this time for the other person
    other_person_in_my_match = or_(  # joining this way also keeps only matches I am part of
        and_(matches_table.c.first_user_id == user_id, other_user.c.id == matches_table.c.second_user_id),
        and_(matches_table.c.second_user_id == user_id, other_user.c.id == matches_table.c.first_user_id),
    )
    connected_query = (
        select(matches_table.c.id, matches_table.c.shared_tags, other_user.c.first_name, other_user.c.id.label("other_id"),
               match_reasons_table.c.reason)
        .join(other_user, other_person_in_my_match).outerjoin(match_reasons_table, match_reasons_table.c.match_id == matches_table.c.id)
        .where(matches_table.c.status == CONNECTED)  # never reveal anything for pending, declined or expired
        .order_by(matches_table.c.id.desc())
    )
    with database_engine.connect() as connection:  # read only
        blocked = blocked_user_ids(connection, user_id)
        match_rows = [row for row in connection.execute(connected_query) if row.other_id not in blocked]  # hidden after a block
        friend_statuses = friend_status_with(connection, user_id, [row.other_id for row in match_rows])
        last_messages = last_message_by_chat(connection, user_id, [row.id for row in match_rows])
        unread = unread_counts(connection, user_id, [row.id for row in match_rows])
    return [
        {"id": match_row.id, "other_first_name": match_row.first_name,
         "shared_tags": split_interest_tags(match_row.shared_tags),
         "friend_status": friend_statuses[match_row.other_id], "last_message": last_messages.get(match_row.id),
         "unread_count": unread[match_row.id], "why_you_might_click": match_row.reason or None}
        for match_row in match_rows
    ]  # the other user's id is used above but never sent: first name and tags only
