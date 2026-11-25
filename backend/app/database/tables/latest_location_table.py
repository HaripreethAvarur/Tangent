"""The latest_locations table: one row per user holding their most recent GPS position."""

from sqlalchemy import Column, DateTime, Float, Integer, Table  # building blocks for a table

from app.database.connection import table_list  # the shared list of all tables

latest_locations_table = Table(
    "latest_locations",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, primary_key=True),  # one row per user, so the user id is the key
    Column("latitude", Float, nullable=False),  # north/south position in degrees
    Column("longitude", Float, nullable=False),  # east/west position in degrees
    Column("updated_at", DateTime(timezone=True), nullable=False),  # when this position arrived (UTC)
)
