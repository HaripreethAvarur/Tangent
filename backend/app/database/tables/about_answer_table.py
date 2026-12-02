"""The about_answers table: what each person wrote in their own words, and its meaning fingerprint.
Never shown to any other person."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table, Text  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

about_answers_table = Table(
    "about_answers",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # one row per person
    Column("answers", Text, nullable=False),  # JSON: {"talk_for_hours": "...", ...}
    Column("fingerprint", String(16), nullable=False),  # short hash of the text; changes whenever the text changes
    Column("meaning", Text, nullable=True),  # JSON list of 384 numbers from the language model; empty until worked out
    Column("updated_at", DateTime(timezone=True), nullable=False),
)
