"""The demo_people table: which accounts are demo people run by the server for alpha testing (see app/demo/)."""

from sqlalchemy import Column, ForeignKey, Integer, String, Table  # table building blocks

from app.database.connection import table_list  # the shared list of all tables

demo_people_table = Table(
    "demo_people",  # table name inside the database
    table_list,  # register it so create_tables makes it
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # the demo person's account
    Column("persona_key", String(40), nullable=False, unique=True),  # which persona in personas.json
)
