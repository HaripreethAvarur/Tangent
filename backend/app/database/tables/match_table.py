"""The matches table: one row each time two nearby people with shared interests are paired."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Table, Text  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

matches_table = Table(
    "matches",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),  # 1, 2, 3, ... given by the database
    Column("first_user_id", Integer, ForeignKey("users.id"), nullable=False),  # always the smaller id
    Column("second_user_id", Integer, ForeignKey("users.id"), nullable=False),  # always the larger id
    Column("shared_tags", Text, nullable=False),  # comma separated, revealed only after both say yes
    Column("distance_bucket", String(20), nullable=False),  # for example "within 50 m"
    Column("first_user_answer", String(10), nullable=False, default="waiting"),  # waiting, yes or no
    Column("second_user_answer", String(10), nullable=False, default="waiting"),
    Column("status", String(10), nullable=False, default="pending"),  # pending, connected, declined, expired
    Column("created_at", DateTime(timezone=True), nullable=False),  # when the pair was matched (UTC)
    Index("ix_matches_pair", "first_user_id", "second_user_id"),  # fast cooldown check and "my matches"
    Index("ix_matches_second_user_id", "second_user_id"),  # "my matches" when I am the second user
    Index("ix_matches_status_created_at", "status", "created_at"),  # fast expiry of old pending matches
)
