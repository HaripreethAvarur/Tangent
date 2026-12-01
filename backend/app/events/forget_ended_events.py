"""Removes memberships of events that have ended, so attendees drop back to campus mode."""

from datetime import datetime, timezone  # to find ended events

from sqlalchemy import delete, select  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.event_membership_table import event_memberships_table  # who is in which event
from app.database.tables.event_table import events_table  # event details


def forget_ended_event_memberships() -> int:
    """Delete memberships of every event whose end time has passed. Returns how many were removed."""
    ended_events = select(events_table.c.id).where(events_table.c.ends_at <= datetime.now(timezone.utc))
    with database_engine.begin() as connection:
        delete_result = connection.execute(delete(event_memberships_table).where(event_memberships_table.c.event_id.in_(ended_events)))
    return delete_result.rowcount
