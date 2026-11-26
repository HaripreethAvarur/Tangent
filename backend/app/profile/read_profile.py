"""Reads a user's own profile: first name, email and interest tags."""

from sqlalchemy import select  # to read the account row

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.user_table import users_table  # where accounts live


def split_interest_tags(stored_tags: str) -> list[str]:
    """Turn "music,chess" into ["music", "chess"], and "" into []."""
    return [tag for tag in stored_tags.split(",") if tag]  # skip the empty piece "".split gives


def read_profile(user_id: int) -> dict:
    """Return the profile as a dictionary with first_name, email and interest_tags."""
    with database_engine.connect() as connection:  # read only
        profile_lookup = select(
            users_table.c.first_name, users_table.c.email, users_table.c.interest_tags
        ).where(users_table.c.id == user_id)
        profile_row = connection.execute(profile_lookup).one()  # the user exists, their token proved it
    return {
        "first_name": profile_row.first_name,
        "email": profile_row.email,
        "interest_tags": split_interest_tags(profile_row.interest_tags),
    }
