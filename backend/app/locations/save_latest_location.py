"""Saves a user's newest GPS position, replacing their previous one."""

from datetime import datetime, timezone  # to stamp when the position arrived

from sqlalchemy import delete, insert  # the two SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.latest_location_table import latest_locations_table  # where positions live


def save_latest_location(user_id: int, latitude: float, longitude: float) -> None:
    """Keep exactly one row per user: remove the old position, then store the new one."""
    with database_engine.begin() as connection:  # begin() commits at the end, or undoes everything on error
        connection.execute(  # forget this user's previous position, if any
            delete(latest_locations_table).where(latest_locations_table.c.user_id == user_id)
        )
        connection.execute(  # store the new position with the current time
            insert(latest_locations_table).values(
                user_id=user_id,
                latitude=latitude,
                longitude=longitude,
                updated_at=datetime.now(timezone.utc),  # always UTC so phones in any timezone agree
            )
        )
    # v2: a single "upsert" statement instead of delete plus insert.
