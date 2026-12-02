"""Decides who I may be matched with right now: same event or both on campus, nobody blocked,
nobody in quiet hours, and within both people's chosen distance."""

from sqlalchemy import Connection  # an open connection

from app.events.current_event import current_event_ids  # campus mode or which event
from app.preferences.matching_preferences import is_quiet_now, preferences_of_users  # distance and quiet hours
from app.safety.blocks import blocked_user_ids  # blocked pairs never match
from app.settings import EVENT_RADIUS_METERS  # the venue radius


def search_radius(connection: Connection, user_id: int) -> tuple[int | None, float]:
    """(my event or None, how far to look). In an event the venue radius applies; otherwise my own choice."""
    my_event_id = current_event_ids(connection, [user_id])[user_id]
    if my_event_id is not None:
        return my_event_id, EVENT_RADIUS_METERS
    return None, preferences_of_users(connection, [user_id])[user_id]["radius_meters"]


def eligible_partners(connection: Connection, user_id: int, my_event_id: int | None,
                      nearby_users: list[tuple[int, float]]) -> list[tuple[int, float]]:
    """Keep only the nearby people who may be matched with me now."""
    other_ids = [other_id for other_id, _ in nearby_users]
    event_of = current_event_ids(connection, other_ids)
    blocked = blocked_user_ids(connection, user_id)  # either side blocked: never again
    preferences = preferences_of_users(connection, [user_id, *other_ids])
    if is_quiet_now(preferences[user_id]):
        return []  # my quiet hours: no buzz for me
    return [(other_id, meters) for other_id, meters in nearby_users
            if event_of[other_id] == my_event_id and other_id not in blocked and not is_quiet_now(preferences[other_id])
            and (my_event_id is not None or meters <= preferences[other_id]["radius_meters"])]  # within their distance too
