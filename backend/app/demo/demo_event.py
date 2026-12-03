"""Keeps the online demo event running (JacHacks, code JACHAX by default), with every event persona in it."""

from datetime import UTC, datetime, timedelta  # event end times

from sqlalchemy import insert, select, update  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.event_table import events_table  # events
from app.database.tables.online_event_table import online_events_table  # online means no distance limit
from app.demo.personas import PERSONAS, is_event_persona  # who attends
from app.events.create_and_join_event import put_user_in_event  # join, leaving any other event
from app.events.current_event import current_event_ids  # who is already in it
from app.events.join_code import clean_join_code  # the code exactly as joining compares it
from app.settings import DEMO_EVENT_CODE, DEMO_EVENT_NAME, EVENT_MAX_DAYS  # "JACHAX", "JacHacks", 7 days


def ensure_demo_event(user_ids: dict[str, int]) -> None:
    """Create the event if needed, keep it from ending, and keep every event persona in it."""
    attendees = [user_ids[persona["key"]] for persona in PERSONAS if is_event_persona(persona)]
    join_code, ends_at = clean_join_code(DEMO_EVENT_CODE)[:6], datetime.now(UTC) + timedelta(days=EVENT_MAX_DAYS)
    with database_engine.begin() as connection:
        event = connection.execute(select(events_table).where(events_table.c.join_code == join_code)).first()
        if event is None:
            event_id = connection.execute(insert(events_table).values(name=DEMO_EVENT_NAME, join_code=join_code,
                created_by_user_id=attendees[0], ends_at=ends_at, created_at=datetime.now(UTC))).inserted_primary_key[0]
            connection.execute(insert(online_events_table).values(event_id=event_id))
        elif event.created_by_user_id not in attendees:
            return  # a real person's event happens to use this code: leave it alone
        else:
            event_id = event.id
            connection.execute(update(events_table).where(events_table.c.id == event_id).values(ends_at=ends_at, name=DEMO_EVENT_NAME))  # never ends
        current = current_event_ids(connection, attendees)
        for attendee_id in attendees:
            if current[attendee_id] != event_id:
                put_user_in_event(connection, attendee_id, event_id)
