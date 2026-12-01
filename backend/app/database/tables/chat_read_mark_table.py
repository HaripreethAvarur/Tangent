"""The chat_read_marks table: the newest message each person has read in each chat, for unread badges."""

from sqlalchemy import Column, ForeignKey, Integer, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

chat_read_marks_table = Table(
    "chat_read_marks",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # whose reading
    Column("match_id", Integer, ForeignKey("matches.id"), primary_key=True),  # in which chat
    Column("last_read_message_id", Integer, nullable=False),  # everything up to this id counts as read
)
