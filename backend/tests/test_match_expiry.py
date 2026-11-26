"""Checks that a pending match nobody finished answering expires after 120 seconds."""

from datetime import datetime, timedelta, timezone  # to make a match look old

from sqlalchemy import select, update  # to age the match and read its status

from app.database.connection import database_engine  # the test database
from app.database.tables.match_table import matches_table  # where matches live
from signup_helper import answer, connected_matches, matched_pair, pending_matches


def make_match_older(match_id: int, seconds: int) -> None:
    """Pretend the match was created this many seconds ago."""
    created_long_ago = datetime.now(timezone.utc) - timedelta(seconds=seconds)
    with database_engine.begin() as connection:
        connection.execute(update(matches_table).where(matches_table.c.id == match_id).values(created_at=created_long_ago))


def test_match_expires_after_120_seconds() -> None:
    hari, sam, match_id = matched_pair(44.0)
    answer(hari, match_id, "yes")  # Hari said yes, Sam never answered
    make_match_older(match_id, 121)  # just past the limit
    assert pending_matches(sam) == []  # the buzz is gone
    with database_engine.connect() as connection:
        status = connection.execute(select(matches_table.c.status).where(matches_table.c.id == match_id)).scalar()
    assert status == "expired"  # reading matches moved it to expired
    late_answer = answer(sam, match_id, "yes")
    assert late_answer.status_code == 409  # a late yes cannot connect
    assert "expired" in late_answer.json()["detail"]
    assert connected_matches(hari) == []  # nothing revealed


def test_match_still_answerable_before_120_seconds() -> None:
    hari, sam, match_id = matched_pair(45.0)
    make_match_older(match_id, 100)  # close to, but within, the limit
    answer(hari, match_id, "yes")
    assert answer(sam, match_id, "yes").json() == {"status": "connected"}
