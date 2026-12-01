"""Checks the combined GET /updates answer and unread message badges."""

from signup_helper import answer, connected_matches, matched_pair, test_client


def updates(headers: dict[str, str]) -> dict:
    return test_client.get("/updates", headers=headers).json()


def test_updates_follow_the_whole_story() -> None:
    hari, sam, match_id = matched_pair(-40.0)
    first = updates(hari)
    assert [match["id"] for match in first["pending_matches"]] == [match_id]  # the buzz
    assert first["connection_ids"] == [] and first["event_name"] is None  # campus mode, nothing revealed
    answer(hari, match_id, "yes")
    answer(sam, match_id, "yes")
    assert updates(hari)["connection_ids"] == [match_id] and updates(hari)["pending_matches"] == []
    test_client.post("/friends/requests", headers=sam, json={"connection_id": match_id})
    assert updates(hari)["incoming_friend_request_count"] == 1


def test_unread_badges_clear_when_the_chat_is_read() -> None:
    hari, sam, match_id = matched_pair(-41.0)
    answer(hari, match_id, "yes")
    answer(sam, match_id, "yes")
    for text in ("hi", "are you at the fountain?"):
        test_client.post(f"/chat/{match_id}/messages", headers=sam, json={"text": text})
    assert updates(hari)["unread_message_count"] == 2
    assert connected_matches(hari)[0]["unread_count"] == 2
    assert updates(sam)["unread_message_count"] == 0  # your own messages are never unread
    test_client.get(f"/chat/{match_id}/messages", headers=hari)  # Hari opens the chat
    assert updates(hari)["unread_message_count"] == 0
    test_client.post(f"/chat/{match_id}/messages", headers=sam, json={"text": "see you"})
    assert connected_matches(hari)[0]["unread_count"] == 1  # only the new one
