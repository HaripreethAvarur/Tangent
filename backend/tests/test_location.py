"""Checks that POST /location saves a position and that a second send overwrites the first."""

from fastapi.testclient import TestClient  # calls the app directly, no real server needed
from sqlalchemy import select  # to read rows back out of the database

from app.database.connection import database_engine  # the test database (see conftest.py)
from app.database.tables.latest_location_table import latest_locations_table  # the table under test
from app.server import app  # the FastAPI app under test

test_client = TestClient(app)  # a fake phone that talks to our app


def read_location_rows(user_id: int) -> list:
    """Return every stored row for one user (there should never be more than one)."""
    with database_engine.connect() as connection:  # read-only connection
        query = select(latest_locations_table).where(latest_locations_table.c.user_id == user_id)
        return list(connection.execute(query))  # turn the result into a plain list


def test_location_is_saved() -> None:
    """A valid position is stored and the server answers saved: true."""
    response = test_client.post("/location", json={"user_id": 1, "latitude": 42.2780, "longitude": -83.7382})
    assert response.status_code == 200  # request accepted
    assert response.json() == {"saved": True}  # the answer the phone expects
    saved_rows = read_location_rows(user_id=1)  # look in the database
    assert len(saved_rows) == 1  # exactly one row for this user
    assert saved_rows[0].latitude == 42.2780  # the right position was stored


def test_second_location_overwrites_the_first() -> None:
    """Sending twice keeps only the newest position."""
    test_client.post("/location", json={"user_id": 2, "latitude": 10.0, "longitude": 20.0})  # first send
    test_client.post("/location", json={"user_id": 2, "latitude": 11.0, "longitude": 21.0})  # second send
    saved_rows = read_location_rows(user_id=2)  # look in the database
    assert len(saved_rows) == 1  # still only one row
    assert (saved_rows[0].latitude, saved_rows[0].longitude) == (11.0, 21.0)  # it is the newest one


def test_impossible_latitude_is_rejected() -> None:
    """A latitude above 90 degrees cannot exist, so the server refuses it."""
    response = test_client.post("/location", json={"user_id": 3, "latitude": 95.0, "longitude": 0.0})
    assert response.status_code == 422  # 422 means the body failed validation
