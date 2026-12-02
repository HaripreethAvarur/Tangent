"""Reads the messages of a connected match that are newer than a given message id."""

from datetime import datetime, UTC  # to label times as UTC

from sqlalchemy import select  # the SQL command we need

from app.chat.chat_access import check_chat_access  # only the two connected people may read
from app.chat.read_marks import mark_read_up_to  # reading a message clears its unread badge
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.chat_message_table import chat_messages_table  # where messages live
from app.settings import CHAT_MESSAGES_PER_READ  # 100


def message_as_dictionary(message_id: int, text: str, sender_user_id: int, reader_user_id: int,
                          created_at: datetime) -> dict:
    """The shape the phone gets: who sent it is only "me or not me", never a user id."""
    if created_at.tzinfo is None:  # SQLite forgets the time zone; every time we store is UTC
        created_at = created_at.replace(tzinfo=UTC)
    created_at = created_at.astimezone(UTC)  # PostgreSQL answers in its own time zone; phones always get UTC
    return {"id": message_id, "text": text, "sent_by_me": sender_user_id == reader_user_id, "created_at": created_at}


def read_messages(user_id: int, match_id: int, after_id: int) -> list[dict]:
    """Messages with an id above after_id, oldest first. after_id=0 gives the whole chat.
    The phone remembers the newest id it has, so each check only downloads new messages."""
    message_query = (
        select(chat_messages_table)
        .where(chat_messages_table.c.match_id == match_id, chat_messages_table.c.id > after_id)
        .order_by(chat_messages_table.c.id)  # ids grow, so this is the order they were sent
        .limit(CHAT_MESSAGES_PER_READ)  # keeps one answer small even for a very long chat
    )
    with database_engine.begin() as connection:  # reads, then records how far I have read
        check_chat_access(connection, user_id, match_id)  # raises if not allowed
        message_rows = list(connection.execute(message_query))
        if message_rows:
            mark_read_up_to(connection, user_id, match_id, message_rows[-1].id)
    return [message_as_dictionary(row.id, row.text, row.sender_user_id, user_id, row.created_at)
            for row in message_rows]
