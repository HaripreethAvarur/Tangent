"""Deletes cities nobody has re-reported for 12 hours, so the server never keeps an old whereabouts."""

from datetime import datetime, timedelta, timezone  # to work out the cutoff

from sqlalchemy import delete  # the SQL command we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.city_presence_table import city_presences_table  # stored cities
from app.settings import CITY_PRESENCE_FRESH_HOURS  # 12 hours


def forget_old_cities() -> int:
    """Delete city reports older than the freshness window. Returns how many were removed."""
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=CITY_PRESENCE_FRESH_HOURS)
    with database_engine.begin() as connection:
        return connection.execute(delete(city_presences_table).where(city_presences_table.c.updated_at < cutoff_time)).rowcount
