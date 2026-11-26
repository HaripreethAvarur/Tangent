"""Checks that positions older than 2 minutes are never matched and are deleted on the next update."""

from datetime import datetime, timedelta, timezone  # to make a position look old

from sqlalchemy import update  # to age a position directly in the database

from app.database.connection import database_engine  # the test database
from app.database.tables.latest_location_table import latest_locations_table  # positions
from app.login.login_tokens import find_user_id_for_token  # token to user id
from signup_helper import pending_matches, send_location, sign_up_with_tags  # shared test steps


def test_stale_location_is_ignored_and_deleted() -> None:
    """A position older than 2 minutes does not match, and is removed by the next update."""
    sleeper = sign_up_with_tags("Sleeper", ["coffee"])
    walker = sign_up_with_tags("Walker", ["coffee"])
    send_location(sleeper, 34.0, 34.0)
    sleeper_id = find_user_id_for_token(sleeper["Authorization"].removeprefix("Bearer "))
    three_minutes_ago = datetime.now(timezone.utc) - timedelta(minutes=3)
    with database_engine.begin() as connection:  # pretend the sleeper closed the app 3 minutes ago
        connection.execute(update(latest_locations_table)
                           .where(latest_locations_table.c.user_id == sleeper_id).values(updated_at=three_minutes_ago))
    send_location(walker, 34.0001, 34.0)  # walker arrives next to the old position
    assert pending_matches(walker) == []  # no match with someone who is not there anymore
    with database_engine.connect() as connection:
        remaining_rows = connection.execute(latest_locations_table.select()
                                            .where(latest_locations_table.c.user_id == sleeper_id)).all()
    assert remaining_rows == []  # the old position was deleted
