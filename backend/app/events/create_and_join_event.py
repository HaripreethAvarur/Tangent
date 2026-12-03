"""Creating an event, joining one with its code, and leaving."""

from datetime import datetime, timedelta, UTC  # event end times

from sqlalchemy import Connection, delete, insert, select  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.event_membership_table import event_memberships_table  # who is in which event
from app.database.tables.event_table import events_table  # event details
from app.database.tables.online_event_table import online_events_table  # events without a distance limit
from app.events.current_event import current_event_ids, describe_event  # my event, and its public details
from app.events.join_code import clean_join_code, new_join_code  # readable codes


def put_user_in_event(connection: Connection, user_id: int, event_id: int) -> None:
    """Move the user into this event, leaving any other event (one event at a time)."""
    connection.execute(delete(event_memberships_table).where(event_memberships_table.c.user_id == user_id))
    connection.execute(insert(event_memberships_table).values(user_id=user_id, event_id=event_id, joined_at=datetime.now(UTC)))


def create_event(user_id: int, name: str, duration_days: int, is_online: bool = False) -> dict:
    """Create an event, put its creator in it, and return its details including the join code.
    In an online event everyone who joins can match, wherever they are."""
    with database_engine.begin() as connection:
        join_code = new_join_code()
        while connection.execute(select(events_table.c.id).where(events_table.c.join_code == join_code)).first():
            join_code = new_join_code()  # extremely rare clash: pick another
        now = datetime.now(UTC)
        insert_result = connection.execute(insert(events_table).values(
            name=name, join_code=join_code, created_by_user_id=user_id, ends_at=now + timedelta(days=duration_days), created_at=now))
        if is_online:
            connection.execute(insert(online_events_table).values(event_id=insert_result.inserted_primary_key[0]))
        put_user_in_event(connection, user_id, insert_result.inserted_primary_key[0])
        return describe_event(connection, insert_result.inserted_primary_key[0])


def join_event(user_id: int, typed_code: str) -> dict:
    """Join a running event by its code. Raises LookupError for an unknown or ended event."""
    with database_engine.begin() as connection:
        event_id = connection.execute(select(events_table.c.id).where(
            events_table.c.join_code == clean_join_code(typed_code), events_table.c.ends_at > datetime.now(UTC))).scalar()
        if event_id is None:
            raise LookupError("No running event with that code")
        put_user_in_event(connection, user_id, event_id)
        return describe_event(connection, event_id)


def leave_event(user_id: int) -> None:
    """Back to normal campus mode."""
    with database_engine.begin() as connection:
        connection.execute(delete(event_memberships_table).where(event_memberships_table.c.user_id == user_id))


def read_my_event(user_id: int) -> dict | None:
    """The event I am in right now, or None."""
    with database_engine.connect() as connection:
        event_id = current_event_ids(connection, [user_id])[user_id]
        return describe_event(connection, event_id) if event_id is not None else None
