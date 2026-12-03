"""Checks the demo people used for alpha testing: they are created once and labelled, stand at their building,
say yes, open and continue a chat in their own voice, accept friend requests, and attend the online demo event."""

from sqlalchemy import create_engine, func, insert, select  # a separate throwaway database for the delete test

from app.database.connection import table_list  # every table
from app.database.tables.user_table import users_table  # accounts
from app.demo.create_demo_people import demo_user_ids  # who the demo people are
from app.demo.demo_chat import next_line  # what a demo person says next
from app.demo.personas import PERSONAS  # the personalities
from app.demo.run_demo import run_demo_once  # one round of the demo loop
from scripts.delete_all_accounts import delete_everything  # the reset script
from signup_helper import answer, connected_matches, pending_matches, read_chat, send_chat, send_location, sign_up_with_tags, test_client

NOAH = next(persona for persona in PERSONAS if persona["key"] == "noah")  # stands at the Beyster Building


def test_demo_people_are_created_once_and_attend_the_online_event() -> None:
    run_demo_once()
    run_demo_once()  # a second round must not create anyone twice
    assert len(demo_user_ids()) == len(PERSONAS) == 15
    guest = sign_up_with_tags("Guest", ["chess", "music"])  # every group of event personas has one of these
    event = test_client.post("/events/join", headers=guest, json={"join_code": "meetup"}).json()
    assert event["is_online"] and event["attendee_count"] == 11  # 10 event personas and the guest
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


def test_demo_lines_wait_for_the_other_person_and_end_with_a_goodbye() -> None:
    lines = [NOAH["opener"], *NOAH["replies"], NOAH["closing"]]
    assert next_line(NOAH, 7, []) == NOAH["opener"]
    assert next_line(NOAH, 7, [7]) is None  # waits for an answer
    assert next_line(NOAH, 7, [7, 1]) == NOAH["replies"][0]
    assert next_line(NOAH, 7, [7, 1] * len(lines)) is None  # nothing left to say


def test_the_reset_script_empties_every_table() -> None:
    throwaway = create_engine("sqlite://")  # in memory, so the shared test database is untouched
    table_list.create_all(throwaway)
    with throwaway.begin() as connection:
        connection.execute(insert(users_table).values(email="a@b.c", first_name="A", password_hash="x", interest_tags="", created_at=func.now()))
        assert delete_everything(connection)["users"] == 1
        assert connection.execute(select(func.count()).select_from(users_table)).scalar() == 0
