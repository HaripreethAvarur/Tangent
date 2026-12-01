"""Checks log out, login token expiry, pausing discovery, and that the speed-up indexes exist."""

from datetime import datetime, timedelta, timezone  # to make a token look old

from sqlalchemy import inspect, update  # inspect lists indexes; update ages a token

from app.database.connection import database_engine  # the test database
from app.database.tables.login_token_table import login_tokens_table  # tokens
from signup_helper import pending_matches, send_location, sign_up_and_get_headers, sign_up_with_tags, test_client


def test_log_out_makes_the_token_useless() -> None:
    headers = sign_up_and_get_headers()
    assert test_client.post("/logout", headers=headers).json() == {"logged_out": True}
    assert test_client.get("/profile", headers=headers).status_code == 401  # copied token no longer works


def test_token_older_than_60_days_is_refused() -> None:
    headers = sign_up_and_get_headers()
    token = headers["Authorization"].removeprefix("Bearer ")
    sixty_one_days_ago = datetime.now(timezone.utc) - timedelta(days=61)
    with database_engine.begin() as connection:
        connection.execute(update(login_tokens_table).where(login_tokens_table.c.token == token).values(created_at=sixty_one_days_ago))
    assert test_client.get("/profile", headers=headers).status_code == 401


def test_paused_discovery_means_no_match() -> None:
    """After DELETE /location my position is gone, so someone arriving next to me does not match."""
    hidden = sign_up_with_tags("Hidden", ["film"])
    arriving = sign_up_with_tags("Arriving", ["film"])
    send_location(hidden, 80.0, 80.0)
    assert test_client.delete("/location", headers=hidden).json() == {"deleted": True}
    send_location(arriving, 80.0001, 80.0)
    assert pending_matches(arriving) == []


def test_speed_up_indexes_exist() -> None:
    database_inspector = inspect(database_engine)
    match_indexes = {index["name"] for index in database_inspector.get_indexes("matches")}
    assert {"ix_matches_pair", "ix_matches_second_user_id", "ix_matches_status_created_at"} <= match_indexes
    assert "ix_chat_messages_match_id_id" in {index["name"] for index in database_inspector.get_indexes("chat_messages")}
    assert "ix_latest_locations_latitude" in {index["name"] for index in database_inspector.get_indexes("latest_locations")}
