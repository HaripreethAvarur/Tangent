"""The travel_settings table: each user's two travel switches. Both are off until the user turns them on."""

from sqlalchemy import Boolean, Column, ForeignKey, Integer, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

travel_settings_table = Table(
    "travel_settings",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # one row per user
    Column("travelling", Boolean, nullable=False, default=False),  # "tell me which friends are in this city"
    Column("visible_to_visiting_friends", Boolean, nullable=False, default=False),  # "friends visiting may see I am here"
)
