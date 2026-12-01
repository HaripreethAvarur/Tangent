"""Checks the background tidy-up: old positions disappear and old matches expire with no phone sending anything.
This is demo step 7: the latest_locations table empties after everyone closes the app."""

from datetime import datetime, timedelta, timezone  # to make rows look old

from fastapi.testclient import TestClient  # used as a context manager, it also runs start and stop code
from sqlalchemy import select, update  # to age rows and read them back

from app.cleanup.regular_cleanup import run_cleanup_once  # the function under test
from app.database.connection import database_engine  # the test database
from app.database.tables.latest_location_table import latest_locations_table  # positions
from app.database.tables.match_table import matches_table  # matches
from app.server import app  # the FastAPI app
from signup_helper import matched_pair  # two users with a pending match


def test_cleanup_removes_old_positions_and_expires_old_matches() -> None:
    hari, sam, match_id = matched_pair(70.0)  # both have fresh positions and a pending match
    three_minutes_ago = datetime.now(timezone.utc) - timedelta(minutes=3)
    with database_engine.begin() as connection:  # pretend both phones closed 3 minutes ago
        connection.execute(update(latest_locations_table)
                           .where(latest_locations_table.c.latitude.between(70.0, 70.001))
                           .values(updated_at=three_minutes_ago))
        connection.execute(update(matches_table).where(matches_table.c.id == match_id).values(created_at=three_minutes_ago))
    run_cleanup_once()  # what the server does by itself every 30 seconds
    with database_engine.connect() as connection:
        remaining_positions = connection.execute(select(latest_locations_table)
                                                 .where(latest_locations_table.c.latitude.between(70.0, 70.001))).all()
        match_status = connection.execute(select(matches_table.c.status).where(matches_table.c.id == match_id)).scalar()
    assert remaining_positions == []  # no GPS data kept once the phones are gone
    assert match_status == "expired"


def test_server_starts_and_stops_with_cleanup_running() -> None:
    """Entering the TestClient runs the start code (cleanup loop begins); leaving runs the stop code."""
    with TestClient(app) as client_with_lifespan:
        assert client_with_lifespan.get("/health").json() == {"status": "ok"}
