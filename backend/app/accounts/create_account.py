"""Creates a new account, refusing an email address that is already taken."""

from datetime import datetime, timezone  # to stamp when the account was made

from sqlalchemy import insert, select  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.user_table import users_table  # where accounts live
from app.login.password_hashing import hash_password  # we store a hash, never the password


def create_account(email: str, password: str, first_name: str) -> int | None:
    """Return the new user's id, or None if an account with this email already exists."""
    normalized_email = email.strip().lower()  # "Hari@UMich.edu " and "hari@umich.edu" are the same person
    with database_engine.begin() as connection:  # one transaction: check, then insert
        email_lookup = select(users_table.c.id).where(users_table.c.email == normalized_email)
        if connection.execute(email_lookup).first() is not None:  # someone already has this email
            return None
        insert_result = connection.execute(
            insert(users_table).values(
                email=normalized_email,
                first_name=first_name.strip(),  # no stray spaces around the name
                password_hash=hash_password(password),  # slow hash, see password_hashing.py
                interest_tags="",  # picked on the next screen
                created_at=datetime.now(timezone.utc),
            )
        )
        return insert_result.inserted_primary_key[0]  # the id the database just gave this user
