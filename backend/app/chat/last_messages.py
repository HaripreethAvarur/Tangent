"""The newest message of each chat, for the preview line in the chats list."""

from sqlalchemy import Connection, func, select  # an open connection and query building blocks

from app.chat.read_messages import message_as_dictionary  # same message shape as the chat itself
from app.database.tables.chat_message_table import chat_messages_table  # where messages live


def last_message_by_chat(connection: Connection, user_id: int, match_ids: list[int]) -> dict[int, dict]:
    """{match_id: newest message} for every chat that has at least one message."""
    newest_ids = (select(func.max(chat_messages_table.c.id))  # the newest message id per chat
                  .where(chat_messages_table.c.match_id.in_(match_ids))
                  .group_by(chat_messages_table.c.match_id))
    rows = connection.execute(select(chat_messages_table).where(chat_messages_table.c.id.in_(newest_ids)))
    return {row.match_id: message_as_dictionary(row.id, row.text, row.sender_user_id, user_id, row.created_at)
            for row in rows}
