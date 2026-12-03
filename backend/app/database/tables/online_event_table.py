"""The online_events table: events where everyone who joins can match, wherever they are (a virtual or hybrid
conference). Kept in its own table so existing databases get it without changing the events table."""

from sqlalchemy import Column, ForeignKey, Integer, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

online_events_table = Table(
    "online_events",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("event_id", Integer, ForeignKey("events.id"), primary_key=True),  # a row here means "online"
)
