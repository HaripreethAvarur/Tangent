"""Checks blocking and reporting: a blocked person disappears for both sides and can never match, chat or befriend again."""

from datetime import UTC, datetime, timedelta  # to move a match past the 24 hour cooldown

from sqlalchemy import select, update  # to age a match and read reports

from app.database.connection import database_engine  # the test database
from app.database.tables.match_table import matches_table  # matches
from app.database.tables.report_table import reports_table  # reports
from signup_helper import connected_pair, connected_matches, pending_matches, send_chat, send_location, sign_up_with_tags, test_client


def test_a_block_hides_everything_for_both_and_stops_future_matches() -> None:
    hari, sam, match_id = connected_pair(-60.0)
    test_client.post("/friends/requests", headers=hari, json={"connection_id": match_id})
    test_client.post("/friends/requests", headers=sam, json={"connection_id": match_id})  # now friends
    assert test_client.post("/safety/block", headers=sam, json={"connection_id": match_id}).json() == {"blocked": True}
    assert connected_matches(hari) == [] and connected_matches(sam) == []  # gone for both
    assert send_chat(hari, match_id, "hello?").status_code == 404  # the chat looks like it never existed
    assert test_client.get("/friends", headers=hari).json()["friends"] == []  # friendship ended
    assert test_client.get("/updates", headers=hari).json()["connection_ids"] == []
    with database_engine.begin() as connection:  # a day passes: the pair cooldown is over
        connection.execute(update(matches_table).where(matches_table.c.id == match_id).values(created_at=datetime.now(UTC) - timedelta(days=2)))
    send_location(hari, -60.0, -60.0)
    send_location(sam, -60.0001, -60.0)
    assert pending_matches(hari) == []  # still never matched again


def test_unblocking_brings_the_connection_back() -> None:
    hari, sam, match_id = connected_pair(-61.0)
    test_client.post("/safety/block", headers=hari, json={"connection_id": match_id})
    blocked = test_client.get("/safety", headers=hari).json()["blocked"]
    assert [person["first_name"] for person in blocked] == ["Sam"]
    assert test_client.get("/safety", headers=sam).json()["blocked"] == []  # Sam is never told who blocked them
    assert test_client.delete(f"/safety/blocks/{blocked[0]['block_id']}", headers=sam).status_code == 404  # only the blocker can undo
    test_client.delete(f"/safety/blocks/{blocked[0]['block_id']}", headers=hari)
    assert connected_matches(hari)[0]["id"] == match_id and send_chat(sam, match_id, "hi again").status_code == 200


def test_a_report_is_saved_and_blocks() -> None:
    hari, sam, match_id = connected_pair(-62.0)
    stranger = sign_up_with_tags("Stranger", ["music"])
    assert test_client.post("/safety/report", headers=stranger, json={"connection_id": match_id, "reason": "spam"}).status_code == 404
    assert test_client.post("/safety/report", headers=hari, json={"connection_id": match_id, "reason": "made up"}).status_code == 422
    answer = test_client.post("/safety/report", headers=hari, json={"connection_id": match_id, "reason": "harassment", "details": "rude"})
    assert answer.json() == {"reported": True, "blocked": True}
    assert connected_matches(sam) == []  # reporting also blocks
    assert test_client.get("/account/export", headers=hari).json()["reports_i_made"][0]["reason"] == "harassment"


def test_reports_survive_account_deletion_without_the_deleted_person() -> None:
    hari, sam, match_id = connected_pair(-63.0)
    test_client.post("/safety/report", headers=hari, json={"connection_id": match_id, "reason": "felt unsafe"})
    sam_email = test_client.get("/profile", headers=sam).json()["email"]
    test_client.post("/account/delete", headers=sam, json={"email": sam_email, "password": "correct horse"})
    with database_engine.connect() as connection:
        reasons = connection.execute(select(reports_table.c.reason, reports_table.c.reported_user_id)
                                     .where(reports_table.c.reason == "felt unsafe")).all()
    assert ("felt unsafe", None) in [tuple(row) for row in reasons]  # kept for safety, no longer tied to an account
