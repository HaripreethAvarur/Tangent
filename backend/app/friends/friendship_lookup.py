"""Small shared lookups for the friends feature: the friendship between two people, and who I am connected with."""

from sqlalchemy import Connection, Row, and_, or_, select  # an open connection, a result row, query building blocks

from app.database.tables.friendship_table import friendships_table  # friend requests
from app.database.tables.match_table import matches_table  # connections
from tangent_core.match_status import CONNECTED  # state name

REQUESTED, ACCEPTED, DECLINED = "requested", "accepted", "declined"  # friendship states


def friendship_between(connection: Connection, first_user_id: int, second_user_id: int) -> Row | None:
    """The friendship row between two people in either direction, or None."""
    either_direction = or_(
        and_(friendships_table.c.requester_user_id == first_user_id, friendships_table.c.receiver_user_id == second_user_id),
        and_(friendships_table.c.requester_user_id == second_user_id, friendships_table.c.receiver_user_id == first_user_id),
    )
    return connection.execute(select(friendships_table).where(either_direction).order_by(friendships_table.c.id.desc())).first()


def other_person_in_connection(connection: Connection, user_id: int, match_id: int) -> int:
    """The other user's id in one of my connected matches. Raises LookupError if it is not my connection."""
    match_row = connection.execute(select(matches_table).where(
        matches_table.c.id == match_id, matches_table.c.status == CONNECTED)).first()
    if match_row is None or user_id not in (match_row.first_user_id, match_row.second_user_id):
        raise LookupError("No such connection")  # same answer for "missing" and "not yours"
    return match_row.second_user_id if match_row.first_user_id == user_id else match_row.first_user_id
