"""Turns passwords into hashes and checks them, using only the Python standard library.
We store "pbkdf2_sha256$iterations$salt$hash" so the password itself is never saved."""

import hashlib  # provides pbkdf2_hmac, a slow on purpose hash made for passwords
import hmac  # provides compare_digest, a comparison that does not leak timing information
import secrets  # cryptographically safe random numbers for the salt

HASH_ITERATIONS = 200_000  # more rounds make guessing slower for an attacker who steals the database


def hash_password(plain_password: str) -> str:
    """Return a string that can check this password later but cannot be turned back into it."""
    salt_hex = secrets.token_hex(16)  # random per user, so equal passwords get different hashes
    hash_hex = hashlib.pbkdf2_hmac(
        "sha256", plain_password.encode("utf-8"), bytes.fromhex(salt_hex), HASH_ITERATIONS
    ).hex()  # the expensive part
    return f"pbkdf2_sha256${HASH_ITERATIONS}${salt_hex}${hash_hex}"  # everything needed to check later


def password_matches(plain_password: str, stored_hash: str) -> bool:
    """True if plain_password is the password that produced stored_hash."""
    algorithm_name, iterations_text, salt_hex, expected_hash_hex = stored_hash.split("$")  # unpack the parts
    if algorithm_name != "pbkdf2_sha256":  # we only ever wrote this format
        return False
    actual_hash_hex = hashlib.pbkdf2_hmac(
        "sha256", plain_password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations_text)
    ).hex()  # redo the same work with the same salt
    return hmac.compare_digest(actual_hash_hex, expected_hash_hex)  # equal only for the right password
