"""The match_reasons table: how a match came about (shared interests or what both wrote), and, when the AI judge
was used, one line on why the two might click. The line is revealed only after both said yes."""

from sqlalchemy import Column, ForeignKey, Integer, String, Table, Text  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

match_reasons_table = Table(
    "match_reasons",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("match_id", Integer, ForeignKey("matches.id"), primary_key=True),
    Column("matched_by", String(12), nullable=False),  # "interests" or "answers"
    Column("reason", Text, nullable=False, default=""),  # empty unless the AI judge wrote one
)
