"""Used by fake_nearby_user.py: logs the fake person in (creating the account the first time) and sets its tags."""

import secrets  # random part for a brand-new fake email

import httpx  # makes HTTP requests, like the phone does

FAKE_USER_PASSWORD = "fake-user-password"  # same for every fake user; these are throwaway test accounts
FAKE_ABOUT = "I love building side projects with machine learning, and I play guitar in a small band on weekends."


def new_fake_email() -> str:
    """A fresh address every run, so the 24 hour cooldown from an earlier test never blocks a new one."""
    return f"fake.{secrets.token_hex(3)}@example.com"


def log_in_or_sign_up(client: httpx.Client, email: str, first_name: str, tags: list[str]) -> dict[str, str]:
    """Log in as the fake user (signing up if needed), set its tags, and return request headers."""
    credentials = {"email": email, "password": FAKE_USER_PASSWORD}
    login_response = client.post("/login", json=credentials)
    if login_response.status_code != 200:  # first time this email is used
        login_response = client.post("/signup", json={**credentials, "first_name": first_name})
        login_response.raise_for_status()  # stop with a clear error if signup failed
    headers = {"Authorization": f"Bearer {login_response.json()['token']}"}
    client.put("/profile", headers=headers, json={"first_name": first_name, "interest_tags": tags}).raise_for_status()
    client.put("/about", headers=headers, json={"answers": {"talk_for_hours": FAKE_ABOUT}})  # so matching by writing can be tried too
    return headers
