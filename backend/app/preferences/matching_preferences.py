"""Reads and saves matching preferences, and answers "is this person in quiet hours right now?"."""

from datetime import UTC, datetime  # the current time

from sqlalchemy import Connection, delete, insert, select  # query building blocks

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.matching_preference_table import matching_preferences_table  # where preferences live
from app.settings import NEARBY_RADIUS_METERS  # 200 m, the default distance

DEFAULT_PREFERENCES = {"radius_meters": NEARBY_RADIUS_METERS, "quiet_hours_enabled": False,
                       "quiet_start_minute": 22 * 60, "quiet_end_minute": 8 * 60, "utc_offset_minutes": 0}


def preferences_of_users(connection: Connection, user_ids: list[int]) -> dict[int, dict]:
    """{user_id: preferences} for many people at once; people who never chose get the defaults."""
    rows = connection.execute(select(matching_preferences_table).where(matching_preferences_table.c.user_id.in_(user_ids)))
    chosen = {row.user_id: {key: getattr(row, key) for key in DEFAULT_PREFERENCES} for row in rows}
    return {user_id: chosen.get(user_id, dict(DEFAULT_PREFERENCES)) for user_id in user_ids}


def is_quiet_now(preferences: dict, now: datetime | None = None) -> bool:
    """True during the person's quiet hours, in their own time zone. Works across midnight (22:00 to 08:00)."""
    if not preferences["quiet_hours_enabled"]:
        return False
    now = now or datetime.now(UTC)
    local_minute = (now.hour * 60 + now.minute + preferences["utc_offset_minutes"]) % (24 * 60)
    start, end = preferences["quiet_start_minute"], preferences["quiet_end_minute"]
    return start <= local_minute < end if start <= end else (local_minute >= start or local_minute < end)


def read_preferences(user_id: int) -> dict:
    with database_engine.connect() as connection:
        return preferences_of_users(connection, [user_id])[user_id]


def save_preferences(user_id: int, preferences: dict) -> dict:
    """Replace my preferences and return them."""
    with database_engine.begin() as connection:
        connection.execute(delete(matching_preferences_table).where(matching_preferences_table.c.user_id == user_id))
        connection.execute(insert(matching_preferences_table).values(user_id=user_id, **preferences))
    return read_preferences(user_id)
