"""Remembers how far each person has read each chat, and counts unread messages from the other person."""

from sqlalchemy import Connection, and_, delete, func, insert, outerjoin, select  # query building blocks

from app.database.tables.chat_message_table import chat_messages_table  # messages
from app.database.tables.chat_read_mark_table import chat_read_marks_table  # how far each person read


def mark_read_up_to(connection: Connection, user_id: int, match_id: int, message_id: int) -> None:
    """Everything up to message_id in this chat is now read by this user (never moves backwards)."""
    mark = chat_read_marks_table.c
    current = connection.execute(select(mark.last_read_message_id).where(mark.user_id == user_id, mark.match_id == match_id)).scalar()
    if current is not None and current >= message_id:
        return  # already read this far
    connection.execute(delete(chat_read_marks_table).where(mark.user_id == user_id, mark.match_id == match_id))
    connection.execute(insert(chat_read_marks_table).values(user_id=user_id, match_id=match_id, last_read_message_id=message_id))


def unread_counts(connection: Connection, user_id: int, match_ids: list[int]) -> dict[int, int]:
    """{match_id: number of messages from the other person I have not read yet}."""
    message, mark = chat_messages_table.c, chat_read_marks_table.c
    messages_with_marks = outerjoin(chat_messages_table, chat_read_marks_table,
                                    and_(mark.match_id == message.match_id, mark.user_id == user_id))
    rows = connection.execute(
        select(message.match_id, func.count()).select_from(messages_with_marks)
        .where(message.match_id.in_(match_ids), message.sender_user_id != user_id,
               message.id > func.coalesce(mark.last_read_message_id, 0))  # no mark yet means nothing read
        .group_by(message.match_id))
    counts = {match_id: 0 for match_id in match_ids}
    counts.update({row[0]: row[1] for row in rows})
    return counts
