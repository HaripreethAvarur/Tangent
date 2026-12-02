"""Checks that people control their own data: full account deletion and a complete, private export."""

from sqlalchemy import func, select  # to count rows left behind

from app.database.connection import database_engine  # the test database
from app.database.tables.chat_message_table import chat_messages_table
from app.database.tables.match_table import matches_table
from app.database.tables.user_table import users_table
from signup_helper import connected_pair, send_chat, test_client


def email_of(headers: dict[str, str]) -> str:
    return test_client.get("/profile", headers=headers).json()["email"]


def test_deleting_an_account_removes_everything_it_owned() -> None:
    hari, sam, match_id = connected_pair(-50.0)
    send_chat(hari, match_id, "hello")
    test_client.post("/friends/requests", headers=hari, json={"connection_id": match_id})
    test_client.post("/events", headers=hari, json={"name": "Hari's meetup"})
    hari_email = email_of(hari)
    wrong = test_client.post("/account/delete", headers=hari, json={"email": hari_email, "password": "not it"})
    assert wrong.status_code == 403  # a borrowed phone without the password cannot delete
    assert test_client.post("/account/delete", headers=hari, json={"email": hari_email, "password": "correct horse"}).json() == {"deleted": True}
    with database_engine.connect() as connection:
        assert connection.execute(select(func.count()).select_from(users_table).where(users_table.c.email == hari_email)).scalar() == 0
        assert connection.execute(select(func.count()).select_from(matches_table).where(matches_table.c.id == match_id)).scalar() == 0
        messages_left = select(func.count()).select_from(chat_messages_table).where(chat_messages_table.c.match_id == match_id)
        assert connection.execute(messages_left).scalar() == 0
    assert test_client.get("/profile", headers=hari).status_code == 401  # the old token is dead
    assert test_client.get("/matches/connected", headers=sam).json()["connected_matches"] == []  # Sam's view stays consistent


def test_export_has_my_data_and_nobody_elses_private_details() -> None:
    hari, sam, match_id = connected_pair(-51.0)
    send_chat(hari, match_id, "my message")
    send_chat(sam, match_id, "sam's private reply")
    exported = test_client.get("/account/export", headers=hari).json()
    assert exported["profile"]["first_name"] == "Hari"
    assert [message["text"] for message in exported["messages_i_sent"]] == ["my message"]
    assert exported["connections"][0]["first_name"] == "Sam"
    text = str(exported)
    assert email_of(sam) not in text and "sam's private reply" not in text  # other people's details stay theirs
    assert "token" not in str(exported["logins_created_at"])  # only when, never the token itself
