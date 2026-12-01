"""Saves one chat message from a user into a connected match."""

from datetime import datetime, timezone  # to stamp when the message was sent

from sqlalchemy import insert  # the SQL command we need

from app.chat.chat_access import check_chat_access  # only the two connected people may send
from app.chat.read_messages import message_as_dictionary  # same shape as reading
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.chat_message_table import chat_messages_table  # where messages live


def send_message(user_id: int, match_id: int, text: str) -> dict:
    """Store the message and return it as {id, text, sent_by_me, created_at}.
    The length (1 to 500 characters) is already checked by the request shape."""
    sent_time = datetime.now(timezone.utc)  # one timestamp for both the database and the answer
    with database_engine.begin() as connection:  # check and insert in one transaction
        check_chat_access(connection, user_id, match_id)  # raises if not allowed
        insert_result = connection.execute(insert(chat_messages_table).values(
            match_id=match_id, sender_user_id=user_id, text=text, created_at=sent_time))
    new_message_id = insert_result.inserted_primary_key[0]  # the id the database just gave it
    return message_as_dictionary(new_message_id, text, user_id, user_id, sent_time)
