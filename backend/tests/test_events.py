"""Checks conference mode: create, join by code, attendees only match each other within the venue radius."""

from datetime import datetime, timedelta, timezone  # to end an event early

import httpx  # the response type the test client returns
from sqlalchemy import update  # to move an event's end time

from app.cleanup.regular_cleanup import run_cleanup_once  # the background tidy-up
from app.database.connection import database_engine  # the test database
from app.database.tables.event_table import events_table  # events
from signup_helper import pending_matches, send_location, sign_up_with_tags, test_client


def create(headers: dict[str, str], name: str = "MHacks 2026") -> dict:
    return test_client.post("/events", headers=headers, json={"name": name, "duration_days": 2}).json()


def join(headers: dict[str, str], code: str) -> httpx.Response:
    return test_client.post("/events/join", headers=headers, json={"join_code": code})


def test_create_and_join_with_a_messy_code() -> None:
    organizer, attendee = sign_up_with_tags("Org", ["startups"]), sign_up_with_tags("Ana", ["startups"])
    event = create(organizer)
    assert len(event["join_code"]) == 6 and event["attendee_count"] == 1  # the creator is in it
    messy_code = event["join_code"][:3].lower() + " - " + event["join_code"][3:].lower()  # "k7m - pq2"
    assert join(attendee, messy_code).json()["attendee_count"] == 2
    assert test_client.get("/events/current", headers=attendee).json()["event"]["name"] == "MHacks 2026"
    assert join(attendee, "ZZZZZZ").status_code == 404


def test_attendees_match_across_the_venue_but_not_with_outsiders() -> None:
    first, second = sign_up_with_tags("First", ["startups"]), sign_up_with_tags("Second", ["startups"])
    outsider = sign_up_with_tags("Outsider", ["startups"])  # same interest, not in the event
    code = create(first)["join_code"]
    join(second, code)
    send_location(first, 20.0, 120.0)
    send_location(outsider, 20.0003, 120.0)  # 33 m away but in campus mode
    send_location(second, 20.0036, 120.0)  # about 400 m away: too far for campus, fine inside an event
    assert [match["distance_bucket"] for match in pending_matches(second)] == ["within 500 m"]
    assert pending_matches(outsider) == []  # events and campus never mix


def test_leaving_and_ended_events_return_to_campus_mode() -> None:
    host, guest = sign_up_with_tags("Host", ["art"]), sign_up_with_tags("Guest", ["art"])
    event = create(host)
    join(guest, event["join_code"])
    assert test_client.post("/events/leave", headers=guest).json() == {"left": True}
    assert test_client.get("/events/current", headers=guest).json() == {"event": None}
    with database_engine.begin() as connection:  # the event finished an hour ago
        connection.execute(update(events_table).where(events_table.c.id == event["id"])
                           .values(ends_at=datetime.now(timezone.utc) - timedelta(hours=1)))
    assert test_client.get("/events/current", headers=host).json() == {"event": None}  # ended events do not count
    assert join(guest, event["join_code"]).status_code == 404  # cannot join a finished event
    assert run_cleanup_once()[2] >= 1  # memberships of ended events are removed


def test_event_name_and_length_are_checked() -> None:
    host = sign_up_with_tags("Host", ["art"])
    assert test_client.post("/events", headers=host, json={"name": "ab"}).status_code == 422  # too short
    assert test_client.post("/events", headers=host, json={"name": "Long one", "duration_days": 8}).status_code == 422
