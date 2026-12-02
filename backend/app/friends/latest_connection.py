"""Finds the chat to open for a friend: the newest connected match between me and them."""

from sqlalchemy import Connection, func, or_, select  # query building blocks

from app.database.tables.match_table import matches_table  # connections
from tangent_core.match_status import CONNECTED  # state name


def latest_connection_ids(connection: Connection, user_id: int, other_user_ids: list[int]) -> dict[int, int]:
    """{other_user_id: newest connected match id}. Every friend has one, because friends start as connections."""
    match = matches_table.c
    other_user = match.first_user_id + match.second_user_id - user_id  # the pair minus me is the other person
    rows = connection.execute(
        select(other_user.label("other_id"), func.max(match.id).label("match_id"))
        .where(match.status == CONNECTED, or_(match.first_user_id == user_id, match.second_user_id == user_id))
        .group_by(other_user))
    return {row.other_id: row.match_id for row in rows if row.other_id in other_user_ids}
