"""Checks who may chat: only the two people of a connected match, with sensible message lengths."""

from signup_helper import answer, connected_pair, matched_pair, read_chat, send_chat, sign_up_with_tags


def test_stranger_cannot_read_or_send() -> None:
    hari, sam, match_id = connected_pair(53.0)
    send_chat(hari, match_id, "only for Sam")
    stranger = sign_up_with_tags("Stranger", ["music"])  # not part of the match
    assert read_chat(stranger, match_id).status_code == 404  # looks like it does not exist
    assert send_chat(stranger, match_id, "hello?").status_code == 404
    assert read_chat(hari, 999_999).status_code == 404  # a match id that does not exist


def test_no_chat_before_both_say_yes_or_after_a_no() -> None:
    hari, sam, match_id = matched_pair(54.0)
    answer(hari, match_id, "yes")  # Sam has not answered yet
    assert send_chat(hari, match_id, "too early").status_code == 409
    answer(sam, match_id, "no")  # declined
    declined_read = read_chat(hari, match_id)
    assert declined_read.status_code == 409
    assert "declined" in declined_read.json()["detail"]


def test_empty_and_too_long_messages_are_rejected() -> None:
    hari, sam, match_id = connected_pair(55.0)
    assert send_chat(hari, match_id, "").status_code == 422
    assert send_chat(hari, match_id, "     ").status_code == 422  # only spaces counts as empty
    assert send_chat(hari, match_id, "x" * 501).status_code == 422
    assert send_chat(hari, match_id, "x" * 500).status_code == 200  # exactly the limit is fine
    assert read_chat(hari, match_id, after_id=-1).status_code == 422  # after_id cannot be negative
