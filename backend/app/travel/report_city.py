"""Stores the city a phone reports, only if the user has turned on a travel switch."""

from datetime import datetime, timezone  # to stamp the report

from sqlalchemy import delete, insert  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.city_presence_table import city_presences_table  # stored cities
from app.travel.travel_settings import read_travel_settings  # the switches


def city_key_and_label(city: str, region: str, country: str) -> tuple[str, str]:
    """("chicago|illinois|united states", "Chicago, Illinois"): one for comparing, one for showing."""
    parts = [part.strip() for part in (city, region, country)]
    city_key = "|".join(part.lower() for part in parts)  # "Chicago" and "chicago " are the same city
    city_label = ", ".join(part for part in parts[:2] if part) or parts[2]
    return city_key, city_label


def report_city(user_id: int, city: str, region: str, country: str) -> str:
    """Save my city and return its label. Raises PermissionError if both travel switches are off."""
    settings = read_travel_settings(user_id)
    if not settings["travelling"] and not settings["visible_to_visiting_friends"]:
        raise PermissionError("Turn on a travel setting first")  # we never store a city nobody asked us to
    city_key, city_label = city_key_and_label(city, region, country)
    with database_engine.begin() as connection:
        connection.execute(delete(city_presences_table).where(city_presences_table.c.user_id == user_id))
        connection.execute(insert(city_presences_table).values(
            user_id=user_id, city_key=city_key, city_label=city_label, updated_at=datetime.now(timezone.utc)))
    return city_label
