"""Which event a user is in right now (an event that has ended no longer counts)."""

from datetime import datetime, UTC  # to ignore ended events

from sqlalchemy import Connection, func, select  # an open connection and query building blocks

from app.database.tables.event_membership_table import event_memberships_table  # who is in which event
from app.database.tables.event_table import events_table  # event details
from app.database.tables.online_event_table import online_events_table  # events without a distance limit


def current_event_ids(connection: Connection, user_ids: list[int]) -> dict[int, int | None]:
    """{user_id: event_id or None} for many users at once. None means normal campus mode."""
    still_running = select(event_memberships_table.c.user_id, event_memberships_table.c.event_id).join(
        events_table, events_table.c.id == event_memberships_table.c.event_id).where(
        event_memberships_table.c.user_id.in_(user_ids), events_table.c.ends_at > datetime.now(UTC))
    in_event = {row.user_id: row.event_id for row in connection.execute(still_running)}
    return {user_id: in_event.get(user_id) for user_id in user_ids}


def describe_event(connection: Connection, event_id: int) -> dict:
    """{id, name, join_code, ends_at, attendee_count, is_online}. Never a list of who is there."""
    event_row = connection.execute(select(events_table).where(events_table.c.id == event_id)).one()
    attendee_count = connection.execute(select(func.count()).select_from(event_memberships_table)
                                        .where(event_memberships_table.c.event_id == event_id)).scalar()
    ends_at = event_row.ends_at if event_row.ends_at.tzinfo else event_row.ends_at.replace(tzinfo=UTC)
    return {"id": event_row.id, "name": event_row.name, "join_code": event_row.join_code,
            "ends_at": ends_at, "attendee_count": attendee_count, "is_online": is_online_event(connection, event_id)}


def is_online_event(connection: Connection, event_id: int) -> bool:
    """True when everyone in this event can match, wherever they are."""
    return connection.execute(select(online_events_table.c.event_id).where(online_events_table.c.event_id == event_id)).first() is not None
