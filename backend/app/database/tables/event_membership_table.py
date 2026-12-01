"""The event_memberships table: which event each user is currently in. At most one event per user."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

event_memberships_table = Table(
    "event_memberships",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # one row per user: one event at a time
    Column("event_id", Integer, ForeignKey("events.id"), nullable=False),
    Column("joined_at", DateTime(timezone=True), nullable=False),
    Index("ix_event_memberships_event_id", "event_id"),  # fast attendee counts
)
