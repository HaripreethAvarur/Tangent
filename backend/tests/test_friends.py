"""Checks friends: separate from connections, request then accept, quiet declines, unfriending."""

import httpx  # the response type the test client returns

from signup_helper import answer, connected_matches, matched_pair, sign_up_with_tags, test_client


def connected(latitude: float) -> tuple[dict, dict, int]:
    """Two users who both said yes, so they are connected but not friends."""
    hari, sam, match_id = matched_pair(latitude)
    answer(hari, match_id, "yes")
    answer(sam, match_id, "yes")
    return hari, sam, match_id


def ask(headers: dict[str, str], connection_id: int) -> httpx.Response:
    return test_client.post("/friends/requests", headers=headers, json={"connection_id": connection_id})


def overview(headers: dict[str, str]) -> dict:
    return test_client.get("/friends", headers=headers).json()


def test_request_then_accept_makes_friends() -> None:
    hari, sam, match_id = connected(89.0)
    assert overview(hari)["friends"] == []  # connecting alone does not make friends
    assert ask(hari, match_id).json() == {"status": "request_sent"}
    assert connected_matches(hari)[0]["friend_status"] == "request_sent"
    assert connected_matches(sam)[0]["friend_status"] == "request_received"
    request = overview(sam)["incoming_requests"][0]
    assert request["first_name"] == "Hari"
    accepted = test_client.post(f"/friends/requests/{request['request_id']}/answer", headers=sam, json={"answer": "accept"})
    assert accepted.json() == {"status": "friends"}
    assert [friend["first_name"] for friend in overview(hari)["friends"]] == ["Sam"]
    assert connected_matches(hari)[0]["friend_status"] == "friends"
    assert ask(hari, match_id).status_code == 409  # already friends


def test_asking_back_accepts_and_decline_stays_quiet() -> None:
    hari, sam, match_id = connected(88.0)
    ask(hari, match_id)
    assert ask(sam, match_id).json() == {"status": "friends"}  # Sam asking back means yes
    nina, omar, second_match = connected(87.0)
    ask(nina, second_match)
    request_id = overview(omar)["incoming_requests"][0]["request_id"]
    test_client.post(f"/friends/requests/{request_id}/answer", headers=omar, json={"answer": "decline"})
    assert connected_matches(nina)[0]["friend_status"] == "request_sent"  # Nina is never told about the decline
    assert ask(omar, second_match).json() == {"status": "request_sent"}  # Omar may change his mind later


def test_strangers_cannot_send_or_answer() -> None:
    hari, sam, match_id = connected(86.0)
    stranger = sign_up_with_tags("Stranger", ["music"])
    assert ask(stranger, match_id).status_code == 404  # not their connection
    ask(hari, match_id)
    request_id = overview(sam)["incoming_requests"][0]["request_id"]
    assert test_client.post(f"/friends/requests/{request_id}/answer", headers=stranger, json={"answer": "accept"}).status_code == 404


def test_unfriend_keeps_the_connection() -> None:
    hari, sam, match_id = connected(85.0)
    ask(hari, match_id)
    ask(sam, match_id)  # now friends
    friendship_id = overview(sam)["friends"][0]["friendship_id"]
    assert test_client.delete(f"/friends/{friendship_id}", headers=sam).json() == {"removed": True}
    assert overview(hari)["friends"] == []
    assert connected_matches(hari)[0]["friend_status"] == "none"  # still connected, can chat
    test_client.post(f"/chat/{match_id}/messages", headers=hari, json={"text": "still here"})
    assert connected_matches(sam)[0]["last_message"]["text"] == "still here"  # chat preview line


def test_friend_carries_the_chat_to_open() -> None:
    hari, sam, match_id = connected(84.0)
    ask(hari, match_id)
    ask(sam, match_id)
    assert overview(hari)["friends"][0]["connection_id"] == match_id
