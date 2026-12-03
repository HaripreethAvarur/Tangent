"""Checks the demo people used for alpha testing: they are created once and labelled, stand at their building,
say yes, open and continue a chat in their own voice, accept friend requests, attend the online demo event,
and follow changes to personas.json."""

import pytest  # monkeypatch

from app.about.save_answers import read_answers  # what a demo person has written
from app.demo.create_demo_people import demo_user_ids, ensure_demo_people  # who the demo people are, and the account step
from app.demo.demo_chat import next_line  # what a demo person says next
from app.demo.personas import PERSONAS  # the personalities
from app.demo.run_demo import run_demo_once  # one round of the demo loop
from app.settings import DEMO_EVENT_CODE  # JACHAX
from signup_helper import answer, connected_matches, pending_matches, read_chat, send_chat, send_location, sign_up_with_tags, test_client

NOAH = next(persona for persona in PERSONAS if persona["key"] == "noah")  # stands at the Beyster Building


def test_demo_people_are_created_once_and_attend_the_online_event() -> None:
    run_demo_once()
    run_demo_once()  # a second round must not create anyone twice
    assert len(demo_user_ids()) == len(PERSONAS) == 15
    guest = sign_up_with_tags("Guest", ["chess", "music"])  # every group of event personas has one of these
    event = test_client.post("/events/join", headers=guest, json={"join_code": DEMO_EVENT_CODE.lower()}).json()
    assert event["is_online"] and event["name"] == "JacHacks" and event["attendee_count"] == 11  # 10 event personas and the guest
    send_location(guest, 30.0, 100.0)  # anywhere in the world
    assert pending_matches(guest)  # whoever is online right now shares a tag
    test_client.post("/events/leave", headers=guest)


def test_a_campus_demo_person_buzzes_at_their_building_says_yes_chats_and_accepts_friends() -> None:
    run_demo_once()
    walker = sign_up_with_tags("Walker", NOAH["tags"][:2])
    send_location(walker, NOAH["latitude"] + 0.00135, NOAH["longitude"])  # 150 m away: too far for a demo person on campus
    assert pending_matches(walker) == []
    send_location(walker, NOAH["latitude"] + 0.0003, NOAH["longitude"])  # about 33 m away: inside the building
    buzz = pending_matches(walker)
    assert len(buzz) == 1
    answer(walker, buzz[0]["id"], "yes")
    run_demo_once()  # Noah says yes, then sends his opening message
    connection = connected_matches(walker)[0]
    assert connection["other_first_name"] == "Noah (demo)"  # labelled, so nobody is fooled
    assert [message["text"] for message in read_chat(walker, connection["id"]).json()["messages"]] == [NOAH["opener"]]
    send_chat(walker, connection["id"], "Hi Noah! Yes, I'm at Beyster.")
    run_demo_once()
    assert read_chat(walker, connection["id"]).json()["messages"][-1]["text"] == NOAH["replies"][0]
    test_client.post("/friends/requests", headers=walker, json={"connection_id": connection["id"]})
    run_demo_once()
    assert [friend["first_name"] for friend in test_client.get("/friends", headers=walker).json()["friends"]] == ["Noah (demo)"]


def test_demo_people_follow_changes_to_their_personality(monkeypatch: pytest.MonkeyPatch) -> None:
    run_demo_once()
    noah_id = demo_user_ids()["noah"]
    changed = {**NOAH, "tags": ["chess"], "answers": {"about_me": "Now I only play chess."}}
    monkeypatch.setattr("app.demo.create_demo_people.PERSONAS", [changed])
    monkeypatch.setattr("app.demo.create_demo_people.up_to_date_keys", set())  # as if the server just restarted
    ensure_demo_people()
    assert read_answers(noah_id) == {"about_me": "Now I only play chess."}
    monkeypatch.undo()
    monkeypatch.setattr("app.demo.create_demo_people.up_to_date_keys", set())
    ensure_demo_people()  # and back to the file
    assert read_answers(noah_id) == NOAH["answers"]


def test_demo_lines_wait_for_the_other_person_and_end_with_a_goodbye() -> None:
    lines = [NOAH["opener"], *NOAH["replies"], NOAH["closing"]]
    assert next_line(NOAH, 7, []) == NOAH["opener"]
    assert next_line(NOAH, 7, [7]) is None  # waits for an answer
    assert next_line(NOAH, 7, [7, 1]) == NOAH["replies"][0]
    assert next_line(NOAH, 7, [7, 1] * len(lines)) is None  # nothing left to say
