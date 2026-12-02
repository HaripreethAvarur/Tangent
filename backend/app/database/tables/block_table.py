"""The blocks table: who blocked whom. A block works both ways: the two never match, chat or see each other again."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

blocks_table = Table(
    "blocks",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),  # the handle used to unblock
    Column("blocker_user_id", Integer, ForeignKey("users.id"), nullable=False),  # who blocked
    Column("blocked_user_id", Integer, ForeignKey("users.id"), nullable=False),  # who was blocked
    Column("created_at", DateTime(timezone=True), nullable=False),
    Index("ix_blocks_blocker", "blocker_user_id"),  # fast "people I blocked"
    Index("ix_blocks_blocked", "blocked_user_id"),  # fast "people who blocked me"
)
