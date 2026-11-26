"""Checks that passwords are hashed, salted and checked correctly."""

from app.login.password_hashing import hash_password, password_matches  # the functions under test


def test_right_password_matches() -> None:
    """The original password checks out against its hash."""
    stored_hash = hash_password("correct horse")
    assert password_matches("correct horse", stored_hash)


def test_wrong_password_does_not_match() -> None:
    """Any other password fails."""
    stored_hash = hash_password("correct horse")
    assert not password_matches("Correct horse", stored_hash)  # even one capital letter differs


def test_hash_never_contains_the_password() -> None:
    """The stored text does not reveal the password, and equal passwords hash differently."""
    first_hash = hash_password("correct horse")
    second_hash = hash_password("correct horse")
    assert "correct horse" not in first_hash  # not stored in plain text
    assert first_hash != second_hash  # random salt makes each hash unique
