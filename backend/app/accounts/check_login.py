"""Checks an email and password pair and returns whose account it is."""

from sqlalchemy import select  # to read the account row

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.user_table import users_table  # where accounts live
from app.login.password_hashing import password_matches  # compares a password with its stored hash


def find_user_id_by_login(email: str, password: str) -> int | None:
    """Return the user id if the email exists and the password is right, otherwise None."""
    normalized_email = email.strip().lower()  # same normalizing as at signup
    with database_engine.connect() as connection:  # read only
        account_lookup = select(users_table.c.id, users_table.c.password_hash).where(
            users_table.c.email == normalized_email
        )
        account_row = connection.execute(account_lookup).first()  # None when the email is unknown
    if account_row is None or not password_matches(password, account_row.password_hash):
        return None  # same answer for "no such email" and "wrong password", so emails cannot be probed
    return account_row.id
