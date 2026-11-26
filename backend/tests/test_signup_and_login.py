"""Checks signup and login: tokens are issued, duplicates and wrong passwords are refused."""

from signup_helper import test_client, unique_test_email  # shared fake phone and email maker


def test_signup_returns_a_token() -> None:
    """A new account gets a long random token."""
    response = test_client.post(
        "/signup", json={"email": unique_test_email(), "password": "correct horse", "first_name": "Hari"}
    )
    assert response.status_code == 200  # account created
    assert len(response.json()["token"]) > 30  # long enough to be unguessable


def test_duplicate_email_is_rejected() -> None:
    """The same email cannot sign up twice, even with different capital letters."""
    email = unique_test_email()  # one address used twice
    first_body = {"email": email, "password": "correct horse", "first_name": "Hari"}
    second_body = {"email": email.upper(), "password": "another one", "first_name": "Sam"}
    assert test_client.post("/signup", json=first_body).status_code == 200  # first time works
    assert test_client.post("/signup", json=second_body).status_code == 409  # 409 means conflict


def test_login_with_right_password_works() -> None:
    """Logging in with the signup password gives a new token."""
    email = unique_test_email()
    test_client.post("/signup", json={"email": email, "password": "correct horse", "first_name": "Hari"})
    response = test_client.post("/login", json={"email": email, "password": "correct horse"})
    assert response.status_code == 200  # logged in
    assert "token" in response.json()  # and got a token


def test_wrong_password_is_rejected() -> None:
    """A wrong password gets 401 and no token."""
    email = unique_test_email()
    test_client.post("/signup", json={"email": email, "password": "correct horse", "first_name": "Hari"})
    response = test_client.post("/login", json={"email": email, "password": "wrong guess"})
    assert response.status_code == 401  # 401 means not logged in
    assert "token" not in response.json()  # nothing handed out


def test_bad_email_and_short_password_are_rejected() -> None:
    """Obviously invalid signups never create an account."""
    bad_email_body = {"email": "hari@umich", "password": "correct horse", "first_name": "Hari"}
    short_password_body = {"email": unique_test_email(), "password": "short", "first_name": "Hari"}
    assert test_client.post("/signup", json=bad_email_body).status_code == 400  # no dot after the @
    assert test_client.post("/signup", json=short_password_body).status_code == 422  # under 8 characters
