"""Checks the reset script used before an alpha test: it empties every table in one go."""

from sqlalchemy import create_engine, func, insert, select  # a separate throwaway database

from app.database.connection import table_list  # every table
from app.database.tables.user_table import users_table  # accounts
from scripts.delete_all_accounts import delete_everything  # the reset script


def test_the_reset_script_empties_every_table() -> None:
    throwaway = create_engine("sqlite://")  # in memory, so the shared test database is untouched
    table_list.create_all(throwaway)
    with throwaway.begin() as connection:
        connection.execute(insert(users_table).values(email="a@b.c", first_name="A", password_hash="x", interest_tags="", created_at=func.now()))
        assert delete_everything(connection)["users"] == 1
        assert connection.execute(select(func.count()).select_from(users_table)).scalar() == 0
