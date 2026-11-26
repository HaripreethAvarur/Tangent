"""The users table: one row per account."""

from sqlalchemy import Column, DateTime, Integer, String, Table, Text  # building blocks for a table

from app.database.connection import table_list  # the shared list of all tables

users_table = Table(
    "users",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),  # 1, 2, 3, ... given by the database
    Column("email", String(254), unique=True, nullable=False),  # stored lowercase; two accounts cannot share one
    Column("first_name", String(40), nullable=False),  # the only name ever shown, and only after both say yes
    Column("password_hash", String(200), nullable=False),  # never the password itself (see password_hashing.py)
    Column("interest_tags", Text, nullable=False, default=""),  # comma separated, for example "music,chess"
    Column("created_at", DateTime(timezone=True), nullable=False),  # when the account was made (UTC)
)
