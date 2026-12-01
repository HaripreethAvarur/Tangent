"""Checks chat rules: only the two connected people can read or send, after_id, and the 500 character limit."""

import httpx  # the response type the test client returns

from signup_helper import answer, matched_pair, sign_up_with_tags, test_client  # shared test steps


def send(headers: dict[str, str], match_id: int, text: str) -> httpx.Response:
    """Send one chat message and return the raw response."""
    return test_client.post(f"/chat/{match_id}/messages", headers=headers, json={"text": text})


def read(headers: dict[str, str], match_id: int, after_id: int = 0) -> httpx.Response:
    """Read messages newer than after_id and return the raw response."""
    return test_client.get(f"/chat/{match_id}/messages", headers=headers, params={"after_id": after_id})


def connected_pair(latitude: float) -> tuple[dict, dict, int]:
    """Two users who both said yes."""
    hari, sam, match_id = matched_pair(latitude)
    answer(hari, match_id, "yes")
    answer(sam, match_id, "yes")
    return hari, sam, match_id


def test_after_id_returns_only_newer_messages() -> None:
    hari, sam, match_id = connected_pair(50.0)
    first_id = send(hari, match_id, "one").json()["id"]
    send(sam, match_id, "two")
    assert [message["text"] for message in read(hari, match_id).json()["messages"]] == ["one", "two"]
    newer_only = read(hari, match_id, after_id=first_id).json()["messages"]
    assert [message["text"] for message in newer_only] == ["two"]  # "one" is not downloaded again
    assert newer_only[0]["sent_by_me"] is False  # Sam wrote it, Hari is reading


def test_no_chat_before_both_said_yes() -> None:
    hari, sam, match_id = matched_pair(51.0)
    answer(hari, match_id, "yes")  # Sam has not answered
    assert send(hari, match_id, "hello?").status_code == 403
    assert read(sam, match_id).status_code == 403


def test_strangers_cannot_read_or_send() -> None:
    hari, sam, match_id = connected_pair(52.0)
    send(hari, match_id, "private")
    stranger = sign_up_with_tags("Stranger", ["music"])
    assert read(stranger, match_id).status_code == 404  # looks like it does not exist
    assert send(stranger, match_id, "let me in").status_code == 404


def test_message_length_limits() -> None:
    hari, sam, match_id = connected_pair(53.0)
    assert send(hari, match_id, "x" * 500).status_code == 200  # exactly the limit is fine
    assert send(hari, match_id, "x" * 501).status_code == 422  # one over is rejected
    assert send(hari, match_id, "   ").status_code == 422  # only spaces counts as empty
