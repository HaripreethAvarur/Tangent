"""The chat_messages table: every message sent between the two people of a connected match."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Table, Text  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

chat_messages_table = Table(
    "chat_messages",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),  # grows with every message, used for after_id
    Column("match_id", Integer, ForeignKey("matches.id"), nullable=False),  # which conversation
    Column("sender_user_id", Integer, ForeignKey("users.id"), nullable=False),  # who wrote it
    Column("text", Text, nullable=False),  # at most 500 characters, checked before saving
    Column("created_at", DateTime(timezone=True), nullable=False),  # when it was sent (UTC)
)
