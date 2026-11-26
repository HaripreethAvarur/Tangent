"""Finds other users whose fresh position is within the nearby radius."""

from datetime import datetime, timedelta, timezone  # to work out the freshness cutoff

from sqlalchemy import select  # to read positions

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.latest_location_table import latest_locations_table  # where positions live
from app.proximity.distance_in_meters import distance_in_meters  # haversine formula
from app.settings import LOCATION_FRESH_SECONDS, NEARBY_RADIUS_METERS  # matching rules


def find_nearby_users(user_id: int, latitude: float, longitude: float) -> list[tuple[int, float]]:
    """Return (other_user_id, distance_meters) for everyone fresh and within the radius, closest first."""
    freshness_cutoff = datetime.now(timezone.utc) - timedelta(seconds=LOCATION_FRESH_SECONDS)
    fresh_positions_query = select(latest_locations_table).where(
        latest_locations_table.c.user_id != user_id,  # never match someone with themselves
        latest_locations_table.c.updated_at >= freshness_cutoff,  # only people with the app open right now
    )
    with database_engine.connect() as connection:  # read only
        fresh_positions = list(connection.execute(fresh_positions_query))
    nearby_users = []  # filled below
    for position in fresh_positions:  # check the exact distance to each fresh position
        meters_apart = distance_in_meters(latitude, longitude, position.latitude, position.longitude)
        if meters_apart <= NEARBY_RADIUS_METERS:
            nearby_users.append((position.user_id, meters_apart))
    return sorted(nearby_users, key=lambda nearby_user: nearby_user[1])  # closest first
    # v2: only load positions in my H3 cell and its neighbours instead of every fresh position.
