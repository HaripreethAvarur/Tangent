"""Checks chat between the two people of a connected match: sending, reading in order, and after_id.
Each test uses its own far-away coordinates so users from different tests never meet."""

from signup_helper import connected_pair, read_chat, send_chat


def test_both_people_send_and_read_in_order() -> None:
    hari, sam, match_id = connected_pair(50.0)
    assert send_chat(hari, match_id, "hi Sam!").status_code == 200
    send_chat(sam, match_id, "hey Hari")
    hari_view = read_chat(hari, match_id).json()["messages"]
    assert [message["text"] for message in hari_view] == ["hi Sam!", "hey Hari"]  # oldest first
    assert [message["sent_by_me"] for message in hari_view] == [True, False]
    sam_view = read_chat(sam, match_id).json()["messages"]
    assert [message["sent_by_me"] for message in sam_view] == [False, True]  # same chat, the other side


def test_after_id_returns_only_newer_messages() -> None:
    hari, sam, match_id = connected_pair(51.0)
    first_id = send_chat(hari, match_id, "one").json()["id"]
    send_chat(sam, match_id, "two")
    newer = read_chat(hari, match_id, after_id=first_id).json()["messages"]
    assert [message["text"] for message in newer] == ["two"]
    last_id = newer[-1]["id"]
    assert read_chat(hari, match_id, after_id=last_id).json()["messages"] == []  # nothing new yet


def test_sent_message_comes_back_trimmed_and_without_sender_id() -> None:
    hari, sam, match_id = connected_pair(52.0)
    saved = send_chat(hari, match_id, "   see you at the library   ").json()
    assert saved["text"] == "see you at the library"  # spaces around the text are removed
    assert saved["sent_by_me"] is True
    assert set(saved) == {"id", "text", "sent_by_me", "created_at"}  # no user ids or names
    assert read_chat(sam, match_id).json()["messages"][0]["created_at"].endswith(("Z", "+00:00"))  # UTC
