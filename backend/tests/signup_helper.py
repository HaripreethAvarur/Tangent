"""Shared by several test files: signs up a fresh test user and returns ready-made request headers."""

import secrets  # random part so every test user has a unique email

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
