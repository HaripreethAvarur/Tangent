"""Reads the messages of one connected match that are newer than the last one the phone already has."""

from datetime import datetime, timezone  # to label stored times as UTC

from sqlalchemy import select  # the SQL command we need

from app.chat.check_chat_access import check_chat_access  # only the two people, only when connected
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.chat_message_table import chat_messages_table  # where messages live
from app.settings import CHAT_MESSAGES_PER_READ  # 100


def as_utc(stored_time: datetime) -> datetime:
    """SQLite hands times back without a timezone; they were saved in UTC, so say so."""
    return stored_time if stored_time.tzinfo else stored_time.replace(tzinfo=timezone.utc)


def read_messages(user_id: int, match_id: int, after_id: int) -> list[dict]:
    """Return [{id, text, sent_by_me, created_at}] with id greater than after_id, oldest first.
    Raises LookupError or ValueError from check_chat_access."""
    messages_query = (
        select(chat_messages_table)
        .where(chat_messages_table.c.match_id == match_id, chat_messages_table.c.id > after_id)
        .order_by(chat_messages_table.c.id)  # oldest first, the order a chat is read in
        .limit(CHAT_MESSAGES_PER_READ)  # the phone asks again with the last id to get the rest
    )
    with database_engine.connect() as connection:  # read only
        check_chat_access(connection, user_id, match_id)
        message_rows = list(connection.execute(messages_query))
    return [
        {"id": row.id, "text": row.text, "sent_by_me": row.sender_user_id == user_id, "created_at": as_utc(row.created_at)}
        for row in message_rows
    ]  # the sender's user id never leaves the server
