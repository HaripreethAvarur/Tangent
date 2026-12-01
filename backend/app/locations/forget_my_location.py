"""Deletes one user's stored position, used when they pause discovery or log out."""

from sqlalchemy import delete  # the SQL command we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.latest_location_table import latest_locations_table  # where positions live


def forget_my_location(user_id: int) -> None:
    """Remove this user's position now instead of waiting for the 2 minute cleanup."""
    with database_engine.begin() as connection:  # commits at the end
        connection.execute(delete(latest_locations_table).where(latest_locations_table.c.user_id == user_id))
