"""The pair_judgements table: the AI judge's score for two people's answers, remembered so it is asked only once
until either person edits their answers."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Table, Text  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

pair_judgements_table = Table(
    "pair_judgements",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("first_user_id", Integer, ForeignKey("users.id"), nullable=False),  # the smaller id of the pair
    Column("second_user_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("fingerprints", String(40), nullable=False),  # both answer fingerprints: a new text means a new judgement
    Column("score", Integer, nullable=False),  # 0 to 100
    Column("reason", Text, nullable=False),  # one short line, shown only after both said yes
    Column("created_at", DateTime(timezone=True), nullable=False),
    Index("ix_pair_judgements_pair", "first_user_id", "second_user_id"),
)
