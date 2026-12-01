"""The login_tokens table: each row is one logged-in phone, identified by a random token."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Table  # building blocks for a table

from app.database.connection import table_list  # the shared list of all tables

login_tokens_table = Table(
    "login_tokens",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("token", String(64), primary_key=True),  # the random secret the phone sends with every request
    Column("user_id", Integer, ForeignKey("users.id"), nullable=False),  # whose login this is
    Column("created_at", DateTime(timezone=True), nullable=False),  # when they logged in (UTC)
    Index("ix_login_tokens_user_id", "user_id"),  # fast "all logins of this user"
)
