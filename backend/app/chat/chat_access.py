"""The one rule both chat functions share: only the two people of a connected match may read or send."""

from sqlalchemy import Connection, select  # an open connection and the SELECT command

from app.database.tables.match_table import matches_table  # where matches live
from app.safety.blocks import blocked_user_ids  # a blocked chat looks like it does not exist
from tangent_core.match_status import CONNECTED  # state name


def check_chat_access(connection: Connection, user_id: int, match_id: int) -> None:
    """Return quietly if this user may use this chat.
    Raises LookupError if the match does not exist or is not theirs,
    and PermissionError if it is theirs but not connected (pending, declined or expired)."""
    match_query = select(matches_table.c.first_user_id, matches_table.c.second_user_id, matches_table.c.status)
    match_row = connection.execute(match_query.where(matches_table.c.id == match_id)).first()
    if match_row is None or user_id not in (match_row.first_user_id, match_row.second_user_id):
        raise LookupError("No such chat")  # same answer for both, so nobody can probe other people's chats
    other_user_id = match_row.second_user_id if match_row.first_user_id == user_id else match_row.first_user_id
    if other_user_id in blocked_user_ids(connection, user_id):
        raise LookupError("No such chat")  # after a block the chat is gone for both
    if match_row.status != CONNECTED:
        raise PermissionError(f"Chat opens only after you both say yes; this match is {match_row.status}")
