"""The whole version 1 story in one test, exactly like the demo: two people sign up, stand 30 m apart,
get buzzed, both say yes, see each other's first name, and chat. Uses only the public API."""

from signup_helper import test_client, unique_test_email  # the fake phone and an email maker


def sign_up(first_name: str, tags: list[str]) -> dict[str, str]:
    """Sign up through the API and pick tags, like a new user on the phone."""
    token = test_client.post("/signup", json={"email": unique_test_email(), "password": "correct horse",
                                              "first_name": first_name}).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    test_client.put("/profile", headers=headers, json={"first_name": first_name, "interest_tags": tags})
    return headers


def test_two_people_meet_and_chat() -> None:
    hari = sign_up("Hari", ["music", "AI and machine learning"])  # demo script step 2
    sam = sign_up("Sam", ["music", "chess"])
    test_client.post("/location", headers=hari, json={"latitude": 60.0, "longitude": 60.0})  # step 3: 30 m apart
    test_client.post("/location", headers=sam, json={"latitude": 60.00027, "longitude": 60.0})

    hari_buzz = test_client.get("/matches/pending", headers=hari).json()["pending_matches"]
    assert hari_buzz == [{"id": hari_buzz[0]["id"], "distance_bucket": "within 50 m", "number_of_shared_tags": 1, "matched_by": "interests"}]
    match_id = hari_buzz[0]["id"]  # both phones buzz for the same match

    for person in (hari, sam):  # step 4: both tap yes
        test_client.post(f"/matches/{match_id}/answer", headers=person, json={"answer": "yes"})
    revealed_to_hari = test_client.get("/matches/connected", headers=hari).json()["connected_matches"][0]
    assert (revealed_to_hari["other_first_name"], revealed_to_hari["shared_tags"]) == ("Sam", ["music"])

    test_client.post(f"/chat/{match_id}/messages", headers=hari, json={"text": "Hi Sam, coffee?"})  # step 5
    test_client.post(f"/chat/{match_id}/messages", headers=sam, json={"text": "Sure, I am by the fountain"})
    sam_sees = test_client.get(f"/chat/{match_id}/messages", headers=sam).json()["messages"]
    assert [(message["text"], message["sent_by_me"]) for message in sam_sees] == [
        ("Hi Sam, coffee?", False), ("Sure, I am by the fountain", True)]

    test_client.post("/location", headers=hari, json={"latitude": 60.0, "longitude": 60.0})  # step 6: meet again
    assert test_client.get("/matches/pending", headers=sam).json()["pending_matches"] == []  # no second buzz
