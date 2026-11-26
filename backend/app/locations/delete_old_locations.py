"""Deletes positions older than the freshness window, so the server never keeps old GPS data."""

from datetime import datetime, timedelta, timezone  # to work out the cutoff time

from sqlalchemy import delete  # the SQL command we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.latest_location_table import latest_locations_table  # where positions live
from app.settings import LOCATION_FRESH_SECONDS  # 120 seconds


def delete_old_locations() -> int:
    """Remove every position older than LOCATION_FRESH_SECONDS and return how many were removed."""
    cutoff_time = datetime.now(timezone.utc) - timedelta(seconds=LOCATION_FRESH_SECONDS)
    with database_engine.begin() as connection:  # commits at the end
        delete_result = connection.execute(
            delete(latest_locations_table).where(latest_locations_table.c.updated_at < cutoff_time)
        )
    return delete_result.rowcount  # number of rows deleted
    # v2: a database that expires rows by itself (Redis with a time to live).
