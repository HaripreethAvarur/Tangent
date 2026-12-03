"""Shared by several test files: signs up a fresh test user and returns ready-made request headers."""

import secrets  # random part so every test user has a unique email

import httpx  # the response type the test client returns

from fastapi.testclient import TestClient  # calls the app directly, no real server needed

from app.server import app  # the FastAPI app under test

test_client = TestClient(app)  # a fake phone that talks to our app


def unique_test_email() -> str:
    """A new email address every call, so tests never collide with each other."""
    return f"tester_{secrets.token_hex(4)}@umich.edu"


def sign_up_and_get_headers(first_name: str = "Tester") -> dict[str, str]:
    """Create a new account and return the Authorization header for it."""
    signup_body = {"email": unique_test_email(), "password": "correct horse", "first_name": first_name}
    token = test_client.post("/signup", json=signup_body).json()["token"]  # signup logs in straight away
    return {"Authorization": f"Bearer {token}"}


def sign_up_with_tags(first_name: str, interest_tags: list[str]) -> dict[str, str]:
    """Create a new account that has already picked these interest tags."""
    headers = sign_up_and_get_headers(first_name)
    test_client.put("/profile", headers=headers, json={"first_name": first_name, "interest_tags": interest_tags})
    return headers


def send_location(headers: dict[str, str], latitude: float, longitude: float) -> None:
    """Report a position for the user behind these headers (this also runs matching)."""
    test_client.post("/location", headers=headers, json={"latitude": latitude, "longitude": longitude})


def pending_matches(headers: dict[str, str]) -> list[dict]:
    """The pending matches the user behind these headers would see."""
    return test_client.get("/matches/pending", headers=headers).json()["pending_matches"]


def connected_matches(headers: dict[str, str]) -> list[dict]:
    """The connected matches (with revealed names) the user behind these headers would see."""
    return test_client.get("/matches/connected", headers=headers).json()["connected_matches"]


def matched_pair(latitude: float, first_name: str = "Hari", second_name: str = "Sam") -> tuple[dict, dict, int]:
    """Two new users sharing "music", placed about 11 m apart. Returns both headers and the match id."""
    first = sign_up_with_tags(first_name, ["music", "AI and machine learning"])
    second = sign_up_with_tags(second_name, ["music", "chess"])
    send_location(first, latitude, latitude)
    send_location(second, latitude + 0.0001, latitude)  # about 11 m north
    return first, second, pending_matches(first)[0]["id"]


def answer(headers: dict[str, str], match_id: int, yes_or_no: str) -> httpx.Response:
    """Send yes or no for a match and return the raw response."""
    return test_client.post(f"/matches/{match_id}/answer", headers=headers, json={"answer": yes_or_no})


def connected_pair(latitude: float) -> tuple[dict, dict, int]:
    """Like matched_pair, but both already said yes, so the two can chat."""
    hari, sam, match_id = matched_pair(latitude)
    answer(hari, match_id, "yes")
    answer(sam, match_id, "yes")
    return hari, sam, match_id


def send_chat(headers: dict[str, str], match_id: int, text: str) -> httpx.Response:
    """Send one chat message and return the raw response."""
    return test_client.post(f"/chat/{match_id}/messages", headers=headers, json={"text": text})


def read_chat(headers: dict[str, str], match_id: int, after_id: int = 0) -> httpx.Response:
    """Read chat messages newer than after_id and return the raw response."""
    return test_client.get(f"/chat/{match_id}/messages", headers=headers, params={"after_id": after_id})


def sign_up_and_write(first_name: str, interest_tag: str, text: str) -> dict[str, str]:
    """Sign up with one tag and answer the first About you question with the given text."""
    headers = sign_up_with_tags(first_name, [interest_tag])
    test_client.put("/about", headers=headers, json={"answers": {"talk_for_hours": text}})  # saved and turned into meaning
    return headers
