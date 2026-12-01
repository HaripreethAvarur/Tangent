"""Accepts or declines a friend request sent to me, and removes a friend."""

from sqlalchemy import delete, or_, select, update  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.friendship_table import friendships_table  # friend requests
from app.friends.friendship_lookup import ACCEPTED, DECLINED, REQUESTED  # states


def answer_friend_request(user_id: int, request_id: int, accept: bool) -> str:
    """Accept or decline a request waiting for me. Returns "friends" or "declined".
    Raises LookupError if there is no such request waiting for me."""
    with database_engine.begin() as connection:
        waiting_request = connection.execute(select(friendships_table.c.id).where(
            friendships_table.c.id == request_id, friendships_table.c.receiver_user_id == user_id,
            friendships_table.c.status == REQUESTED)).first()
        if waiting_request is None:
            raise LookupError("No such friend request")
        new_status = ACCEPTED if accept else DECLINED  # a decline is quiet: the sender still sees "request sent"
        connection.execute(update(friendships_table).where(friendships_table.c.id == request_id).values(status=new_status))
    return "friends" if accept else "declined"


def remove_friend(user_id: int, friendship_id: int) -> None:
    """Unfriend: either person can delete an accepted friendship. Raises LookupError if it is not mine."""
    i_am_in_it = or_(friendships_table.c.requester_user_id == user_id, friendships_table.c.receiver_user_id == user_id)
    with database_engine.begin() as connection:
        delete_result = connection.execute(delete(friendships_table).where(
            friendships_table.c.id == friendship_id, friendships_table.c.status == ACCEPTED, i_am_in_it))
    if delete_result.rowcount == 0:
        raise LookupError("No such friend")
