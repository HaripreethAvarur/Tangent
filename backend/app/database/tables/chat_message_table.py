"""The chat_messages table: one row per message sent inside a connected match."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Table, Text  # building blocks for a table

from app.database.connection import table_list  # the shared list of all tables

chat_messages_table = Table(
    "chat_messages",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),  # 1, 2, 3, ... also gives the message order
    Column("match_id", Integer, ForeignKey("matches.id"), nullable=False, index=True),  # which chat this is in
    Column("sender_user_id", Integer, ForeignKey("users.id"), nullable=False),  # who wrote it; never sent to phones
    Column("text", Text, nullable=False),  # the message itself, at most 500 characters (checked on the way in)
    Column("created_at", DateTime(timezone=True), nullable=False),  # when it was sent (UTC)
)
