"""Who could be matched with me right now, before any rules: people near me, or, in an online event,
every attendee who has the app open, wherever they are."""

from datetime import UTC, datetime, timedelta  # to work out the freshness cutoff

from sqlalchemy import select  # query building blocks

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.event_membership_table import event_memberships_table  # who is in which event
from app.database.tables.latest_location_table import latest_locations_table  # fresh positions
from app.events.current_event import is_online_event  # events without a distance limit
from app.matching.eligible_partners import search_radius  # my event and how far to look
from app.proximity.nearby_users import find_nearby_users  # the normal, nearby search
from app.settings import LOCATION_FRESH_SECONDS  # 120 seconds
from tangent_core.distance_in_meters import distance_in_meters  # kept for ordering, never shown

ONLINE_EVENT_LABEL = "at your online event"  # shown instead of a distance (fits the 20 character column)


def online_event_attendees(user_id: int, event_id: int, latitude: float, longitude: float) -> list[tuple[int, float]]:
    """(other_user_id, meters) for every attendee of this event with the app open right now, closest first."""
    freshness_cutoff = datetime.now(UTC) - timedelta(seconds=LOCATION_FRESH_SECONDS)
    attendee_positions = select(latest_locations_table).join(
        event_memberships_table, event_memberships_table.c.user_id == latest_locations_table.c.user_id).where(
        event_memberships_table.c.event_id == event_id, latest_locations_table.c.user_id != user_id,
        latest_locations_table.c.updated_at >= freshness_cutoff)
    with database_engine.connect() as connection:
        positions = list(connection.execute(attendee_positions))
    attendees = [(position.user_id, distance_in_meters(latitude, longitude, position.latitude, position.longitude)) for position in positions]
    return sorted(attendees, key=lambda attendee: attendee[1])


def find_candidates(user_id: int, latitude: float, longitude: float) -> tuple[int | None, list[tuple[int, float]], bool]:
    """(my event or None, [(other_user_id, meters)], whether my event is online)."""
    with database_engine.connect() as connection:
        my_event_id, radius_meters = search_radius(connection, user_id)  # venue radius, or my chosen distance
        is_online = my_event_id is not None and is_online_event(connection, my_event_id)
    if is_online:
        return my_event_id, online_event_attendees(user_id, my_event_id, latitude, longitude), True
    return my_event_id, find_nearby_users(user_id, latitude, longitude, radius_meters), False
