"""Used by fake_nearby_user.py: once you are connected, the fake person answers every chat message you send."""

import time  # to wait between chat checks

import httpx  # makes HTTP requests, like the phone does

CHECK_CHAT_EVERY_SECONDS = 3  # same rhythm as the phone's chat screen


def reply_to_new_messages(client: httpx.Client, headers: dict[str, str], last_seen_ids: dict[int, int]) -> None:
    """For every connected match, read messages not seen before and answer each one from the other person."""
    for connection in client.get("/matches/connected", headers=headers).json()["connected_matches"]:
        match_id = connection["id"]
        chat_path = f"/chat/{match_id}/messages"
        new_messages = client.get(chat_path, headers=headers, params={"after_id": last_seen_ids.get(match_id, 0)})
        for message in new_messages.json()["messages"]:
            last_seen_ids[match_id] = message["id"]  # never handle the same message twice
            if message["sent_by_me"]:
                continue  # do not answer our own replies
            print(f"  {connection['other_first_name']} wrote: {message['text']}")
            reply_text = f"Hi {connection['other_first_name']}, fake user here. You said: {message['text']}"[:500]
            client.post(chat_path, headers=headers, json={"text": reply_text}).raise_for_status()


def wait_and_reply(client: httpx.Client, headers: dict[str, str], last_seen_ids: dict[int, int], seconds: int) -> None:
    """Wait this many seconds, answering chat messages every 3 seconds meanwhile."""
    for _ in range(seconds // CHECK_CHAT_EVERY_SECONDS):
        time.sleep(CHECK_CHAT_EVERY_SECONDS)
        reply_to_new_messages(client, headers, last_seen_ids)
