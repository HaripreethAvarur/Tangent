"""The city_presences table: the city (never GPS) of users who turned on a travel switch.
Deleted when both switches are off, and after 12 hours without an update."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

city_presences_table = Table(
    "city_presences",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # one city per user
    Column("city_key", String(200), nullable=False),  # "chicago|illinois|united states", for comparing
    Column("city_label", String(120), nullable=False),  # "Chicago, Illinois", for showing
    Column("updated_at", DateTime(timezone=True), nullable=False),  # when the phone last reported it
    Index("ix_city_presences_city_key", "city_key"),  # fast "who is in this city"
)
