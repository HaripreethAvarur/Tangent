"""Works out, for each of my connections, which friend button the app should show."""

from sqlalchemy import Connection, and_, or_, select  # query building blocks

from app.database.tables.friendship_table import friendships_table  # friend requests
from app.friends.friendship_lookup import ACCEPTED, REQUESTED  # states


def friend_status_with(connection: Connection, user_id: int, other_user_ids: list[int]) -> dict[int, str]:
    """{other_user_id: status} with status one of "none", "request_sent", "request_received", "friends".
    A request the other person declined still shows as "request_sent", so a decline is never announced."""
    statuses = {other_user_id: "none" for other_user_id in other_user_ids}  # default: no friendship yet
    rows = connection.execute(select(friendships_table).where(or_(
        and_(friendships_table.c.requester_user_id == user_id, friendships_table.c.receiver_user_id.in_(other_user_ids)),
        and_(friendships_table.c.receiver_user_id == user_id, friendships_table.c.requester_user_id.in_(other_user_ids)),
    )))
    for row in rows:
        i_asked = row.requester_user_id == user_id
        other_user_id = row.receiver_user_id if i_asked else row.requester_user_id
        if row.status == ACCEPTED:
            statuses[other_user_id] = "friends"
        elif i_asked:
            statuses[other_user_id] = "request_sent"  # waiting, or quietly declined
        elif row.status == REQUESTED:
            statuses[other_user_id] = "request_received"  # they asked me and I have not answered
    return statuses
