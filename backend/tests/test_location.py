"""Checks that POST /location saves the logged-in user's position and that a second send overwrites the first."""

from sqlalchemy import select  # to read rows back out of the database

from app.database.connection import database_engine  # the test database (see conftest.py)
from app.database.tables.latest_location_table import latest_locations_table  # the table under test
from app.login.login_tokens import find_user_id_for_token  # to learn which user a token belongs to
from signup_helper import sign_up_and_get_headers, test_client  # shared fake phone and signup


def read_location_rows(headers: dict[str, str]) -> list:
    """Return every stored row for the user behind these headers (never more than one)."""
    user_id = find_user_id_for_token(headers["Authorization"].removeprefix("Bearer "))
    with database_engine.connect() as connection:  # read-only connection
        query = select(latest_locations_table).where(latest_locations_table.c.user_id == user_id)
        return list(connection.execute(query))  # turn the result into a plain list


def test_location_is_saved() -> None:
    """A valid position is stored under the logged-in user and the server answers saved: true."""
    headers = sign_up_and_get_headers()
    response = test_client.post("/location", headers=headers, json={"latitude": 42.2780, "longitude": -83.7382})
    assert response.status_code == 200  # request accepted
    assert response.json() == {"saved": True}  # the answer the phone expects
    saved_rows = read_location_rows(headers)  # look in the database
    assert len(saved_rows) == 1  # exactly one row for this user
    assert saved_rows[0].latitude == 42.2780  # the right position was stored


def test_second_location_overwrites_the_first() -> None:
    """Sending twice keeps only the newest position."""
    headers = sign_up_and_get_headers()
    test_client.post("/location", headers=headers, json={"latitude": 10.0, "longitude": 20.0})  # first send
    test_client.post("/location", headers=headers, json={"latitude": 11.0, "longitude": 21.0})  # second send
    saved_rows = read_location_rows(headers)  # look in the database
    assert len(saved_rows) == 1  # still only one row
    assert (saved_rows[0].latitude, saved_rows[0].longitude) == (11.0, 21.0)  # it is the newest one


def test_impossible_latitude_is_rejected() -> None:
    """A latitude above 90 degrees cannot exist, so the server refuses it."""
    response = test_client.post("/location", headers=sign_up_and_get_headers(), json={"latitude": 95.0, "longitude": 0.0})
    assert response.status_code == 422  # 422 means the body failed validation
