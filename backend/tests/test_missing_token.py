"""Checks that every endpoint behind login refuses requests without a valid token."""

from signup_helper import test_client  # shared fake phone

PROTECTED_REQUESTS = [  # (method, path, body) for every endpoint that needs a login
    ("GET", "/interest-tags", None),
    ("GET", "/profile", None),
    ("PUT", "/profile", {"first_name": "Sam", "interest_tags": ["music"]}),
    ("POST", "/location", {"latitude": 42.0, "longitude": -83.0}),
]


def test_missing_token_is_rejected() -> None:
    """No Authorization header at all gets 401."""
    for method, path, body in PROTECTED_REQUESTS:
        response = test_client.request(method, path, json=body)  # no headers
        assert response.status_code == 401, path  # the path is printed if this fails


def test_made_up_token_is_rejected() -> None:
    """A token the server never issued gets 401."""
    fake_headers = {"Authorization": "Bearer not-a-real-token"}
    for method, path, body in PROTECTED_REQUESTS:
        response = test_client.request(method, path, json=body, headers=fake_headers)
        assert response.status_code == 401, path
