"""Checks that guessing passwords, mass sign ups and message flooding are stopped with 429."""

import pytest  # monkeypatch switches the limits on for these tests only

from app import settings  # RATE_LIMITS_ENABLED
from app.safety import rate_limit  # the attempt counts
from signup_helper import connected_pair, send_chat, sign_up_and_get_headers, test_client, unique_test_email


@pytest.fixture
def limits_on(monkeypatch: pytest.MonkeyPatch):
    """Turn rate limits on, with fresh counts, and off again after the test."""
    monkeypatch.setattr(settings, "RATE_LIMITS_ENABLED", True)
    rate_limit.attempt_times_by_key.clear()
    yield
    rate_limit.attempt_times_by_key.clear()


def test_password_guessing_is_stopped(limits_on: None) -> None:
    email = unique_test_email()
    test_client.post("/signup", json={"email": email, "password": "correct horse", "first_name": "Hari"})
    answers = [test_client.post("/login", json={"email": email, "password": f"guess {attempt}"}).status_code for attempt in range(12)]
    assert answers[:10] == [401] * 10  # ten wrong guesses are answered normally
    assert answers[10:] == [429, 429]  # then the door closes for 15 minutes
    assert test_client.post("/login", json={"email": email, "password": "correct horse"}).status_code == 429  # even the right one


def test_mass_signups_are_stopped(limits_on: None) -> None:
    answers = [test_client.post("/signup", json={"email": unique_test_email(), "password": "correct horse", "first_name": "Bot"}).status_code
               for _ in range(21)]
    assert answers.count(200) == 20 and answers[-1] == 429


def test_message_flooding_is_stopped(monkeypatch: pytest.MonkeyPatch) -> None:
    hari, sam, match_id = connected_pair(-52.0)  # set up before the limits are on
    monkeypatch.setattr(settings, "RATE_LIMITS_ENABLED", True)
    rate_limit.attempt_times_by_key.clear()
    answers = [send_chat(hari, match_id, f"spam {number}").status_code for number in range(31)]
    rate_limit.attempt_times_by_key.clear()
    assert answers[:30] == [200] * 30 and answers[30] == 429


def test_rate_limit_memory_is_trimmed() -> None:
    rate_limit.attempt_times_by_key["old:key"]  # an empty entry, as left after its attempts expired
    assert rate_limit.forget_quiet_keys() >= 1
    assert sign_up_and_get_headers()  # normal use still works with limits off
