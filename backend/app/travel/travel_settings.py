"""Reads and saves a user's two travel switches. Turning both off deletes their stored city at once."""

from sqlalchemy import delete, insert, select  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.city_presence_table import city_presences_table  # stored cities
from app.database.tables.travel_setting_table import travel_settings_table  # the switches


def read_travel_settings(user_id: int) -> dict[str, bool]:
    """{travelling, visible_to_visiting_friends}; both false for someone who never touched them."""
    with database_engine.connect() as connection:
        row = connection.execute(select(travel_settings_table).where(travel_settings_table.c.user_id == user_id)).first()
    return {"travelling": bool(row and row.travelling), "visible_to_visiting_friends": bool(row and row.visible_to_visiting_friends)}


def save_travel_settings(user_id: int, travelling: bool, visible_to_visiting_friends: bool) -> dict[str, bool]:
    """Save both switches and return them."""
    with database_engine.begin() as connection:
        connection.execute(delete(travel_settings_table).where(travel_settings_table.c.user_id == user_id))
        connection.execute(insert(travel_settings_table).values(
            user_id=user_id, travelling=travelling, visible_to_visiting_friends=visible_to_visiting_friends))
        if not travelling and not visible_to_visiting_friends:  # nothing needs my city any more
            connection.execute(delete(city_presences_table).where(city_presences_table.c.user_id == user_id))
    return {"travelling": travelling, "visible_to_visiting_friends": visible_to_visiting_friends}
