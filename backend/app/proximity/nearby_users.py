"""Finds other users whose fresh position is within a given radius."""

import math  # cos and radians for the search box
from datetime import datetime, timedelta, timezone  # to work out the freshness cutoff

from sqlalchemy import select  # to read positions

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.latest_location_table import latest_locations_table  # where positions live
from app.proximity.distance_in_meters import distance_in_meters  # haversine formula
from app.settings import LOCATION_FRESH_SECONDS  # 120 seconds

METERS_PER_DEGREE_OF_LATITUDE = 111_320  # roughly the same everywhere on Earth


def find_nearby_users(user_id: int, latitude: float, longitude: float, radius_meters: float) -> list[tuple[int, float]]:
    """Return (other_user_id, distance_meters) for everyone fresh and within the radius, closest first."""
    freshness_cutoff = datetime.now(timezone.utc) - timedelta(seconds=LOCATION_FRESH_SECONDS)
    # A square box around me that the database can search quickly with the latitude index.
    # Longitude degrees shrink towards the poles, so the box is wider in degrees there.
    latitude_margin = radius_meters / METERS_PER_DEGREE_OF_LATITUDE
    longitude_margin = radius_meters / (METERS_PER_DEGREE_OF_LATITUDE * max(math.cos(math.radians(latitude)), 0.01))
    box_query = select(latest_locations_table).where(
        latest_locations_table.c.user_id != user_id,  # never match someone with themselves
        latest_locations_table.c.updated_at >= freshness_cutoff,  # only people with the app open right now
        latest_locations_table.c.latitude.between(latitude - latitude_margin, latitude + latitude_margin),
        latest_locations_table.c.longitude.between(longitude - longitude_margin, longitude + longitude_margin),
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
