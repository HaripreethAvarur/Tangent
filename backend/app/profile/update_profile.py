"""Changes a user's first name and interest tags."""

from sqlalchemy import update  # the SQL command we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.user_table import users_table  # where accounts live
from app.interests.interest_tag_list import INTEREST_TAGS  # the only tags allowed


def find_unknown_tags(chosen_tags: list[str]) -> list[str]:
    """Return every chosen tag that is not in the fixed list (empty list means all are fine)."""
    return [tag for tag in chosen_tags if tag not in INTEREST_TAGS]


def update_profile(user_id: int, first_name: str, chosen_tags: list[str]) -> None:
    """Save the new first name and tags. Tags must already be checked with find_unknown_tags."""
    unique_tags = list(dict.fromkeys(chosen_tags))  # drop repeats but keep the user's order
    with database_engine.begin() as connection:  # commits at the end
        connection.execute(
            update(users_table)
            .where(users_table.c.id == user_id)  # only this user's row
            .values(first_name=first_name.strip(), interest_tags=",".join(unique_tags))
        )
