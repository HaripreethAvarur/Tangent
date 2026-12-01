"""The events table: conferences and other gatherings that people join with a short code."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

events_table = Table(
    "events",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(60), nullable=False),  # for example "MHacks 2026"
    Column("join_code", String(6), nullable=False, unique=True),  # for example "K7MPQ2", shared by the organizer
    Column("created_by_user_id", Integer, ForeignKey("users.id"), nullable=False),  # whoever created it
    Column("ends_at", DateTime(timezone=True), nullable=False),  # after this nobody can join and matching stops
    Column("created_at", DateTime(timezone=True), nullable=False),
)
