"""Used by fake_nearby_user.py: prints new chat messages from people the fake user connected with,
and answers each new batch with one friendly automatic reply."""

import httpx  # makes HTTP requests, like the phone does

AUTOMATIC_REPLY = "Hi! I am a fake test user, but nice to meet you :)"


def reply_to_new_messages(client: httpx.Client, headers: dict[str, str], newest_seen_ids: dict[int, int]) -> None:
    """For every connected match: download messages newer than the last seen one, print them, reply once."""
    for connection in client.get("/matches/connected", headers=headers).json()["connected_matches"]:
        match_id = connection["id"]
        after_id = newest_seen_ids.get(match_id, 0)  # 0 means the whole chat the first time
        messages = client.get(f"/chat/{match_id}/messages", headers=headers,
                              params={"after_id": after_id}).json()["messages"]
        if not messages:
            continue  # nothing new in this chat
        newest_seen_ids[match_id] = messages[-1]["id"]  # next time only download what is newer
        their_messages = [message for message in messages if not message["sent_by_me"]]
        for message in their_messages:
            print(f"  {connection['other_first_name']} says: {message['text']}")
        if their_messages:  # one reply per batch, never a reply to our own reply
            client.post(f"/chat/{match_id}/messages", headers=headers, json={"text": AUTOMATIC_REPLY})
            print(f"  Replied: {AUTOMATIC_REPLY}")
