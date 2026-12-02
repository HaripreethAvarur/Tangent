"""The reports table: a person reported someone they connected with, for the maintainers to review.
If either account is later deleted, its id here becomes empty, but the report itself is kept for safety."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table, Text  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

reports_table = Table(
    "reports",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("reporter_user_id", Integer, ForeignKey("users.id"), nullable=True),  # empty after the reporter deletes their account
    Column("reported_user_id", Integer, ForeignKey("users.id"), nullable=True),  # empty after the reported account is deleted
    Column("reason", String(40), nullable=False),  # one of REPORT_REASONS
    Column("details", Text, nullable=False, default=""),  # optional words from the reporter, at most 500 characters
    Column("created_at", DateTime(timezone=True), nullable=False),
)
