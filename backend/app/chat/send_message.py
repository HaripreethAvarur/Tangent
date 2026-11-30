"""Saves one chat message from one of the two people of a connected match."""

from datetime import datetime, timezone  # to stamp when the message was sent

from sqlalchemy import insert  # the SQL command we need

from app.chat.check_chat_access import check_chat_access  # only the two people, only when connected
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.chat_message_table import chat_messages_table  # where messages live


def send_message(user_id: int, match_id: int, text: str) -> dict:
    """Store the message and return it as {id, text, sent_by_me, created_at}.
    Raises LookupError or ValueError from check_chat_access. The text was already checked for length."""
    sent_at = datetime.now(timezone.utc)
    with database_engine.begin() as connection:  # one transaction: check, then write
        check_chat_access(connection, user_id, match_id)
        insert_result = connection.execute(insert(chat_messages_table).values(
            match_id=match_id, sender_user_id=user_id, text=text, created_at=sent_at))
    new_message_id = insert_result.inserted_primary_key[0]  # the id the database just gave the row
    return {"id": new_message_id, "text": text, "sent_by_me": True, "created_at": sent_at}
