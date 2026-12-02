"""Finds other users whose fresh position is within a given radius."""

from datetime import datetime, timedelta, timezone  # to work out the freshness cutoff

from sqlalchemy import select  # to read positions

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.latest_location_table import latest_locations_table  # where positions live
from app.settings import LOCATION_FRESH_SECONDS  # 120 seconds
from tangent_core.distance_in_meters import distance_in_meters  # haversine formula
from tangent_core.search_box import search_box  # quick box around a point


def find_nearby_users(user_id: int, latitude: float, longitude: float, radius_meters: float) -> list[tuple[int, float]]:
    """Return (other_user_id, distance_meters) for everyone fresh and within the radius, closest first."""
    freshness_cutoff = datetime.now(timezone.utc) - timedelta(seconds=LOCATION_FRESH_SECONDS)
    lowest_latitude, highest_latitude, lowest_longitude, highest_longitude = search_box(latitude, longitude, radius_meters)
    box_query = select(latest_locations_table).where(
        latest_locations_table.c.user_id != user_id,  # never match someone with themselves
        latest_locations_table.c.updated_at >= freshness_cutoff,  # only people with the app open right now
        latest_locations_table.c.latitude.between(lowest_latitude, highest_latitude),  # fast with the latitude index
        latest_locations_table.c.longitude.between(lowest_longitude, highest_longitude),
    )
    with database_engine.connect() as connection:  # read only
        positions_in_box = list(connection.execute(box_query))
    nearby_users = []  # the box has corners, so check the exact round distance for each
    for position in positions_in_box:
        meters_apart = distance_in_meters(latitude, longitude, position.latitude, position.longitude)
        if meters_apart <= radius_meters:
            nearby_users.append((position.user_id, meters_apart))
    return sorted(nearby_users, key=lambda nearby_user: nearby_user[1])  # closest first
    # v2: H3 hexagon cells instead of a box, so the server never needs raw GPS at all.
