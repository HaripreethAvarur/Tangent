"""The matching_preferences table: each person's discovery distance and quiet hours. No row means the defaults."""

from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

matching_preferences_table = Table(
    "matching_preferences",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # one row per person
    Column("radius_meters", Float, nullable=False),  # 200 (campus) or 1000 (neighbourhood)
    Column("quiet_hours_enabled", Boolean, nullable=False),
    Column("quiet_start_minute", Integer, nullable=False),  # minutes after local midnight, for example 1320 is 22:00
    Column("quiet_end_minute", Integer, nullable=False),  # for example 480 is 08:00
    Column("utc_offset_minutes", Integer, nullable=False),  # the phone's time zone, so "22:00" means the person's 22:00
)
