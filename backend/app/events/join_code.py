"""Makes short, easy to read join codes like "K7MPQ2"."""

import secrets  # cryptographically safe random choices

READABLE_CHARACTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no 0/O, 1/I/L, so codes are easy to read aloud
JOIN_CODE_LENGTH = 6  # 31 to the power 6 is about 900 million possible codes


def new_join_code() -> str:
    """A random 6 character code."""
    return "".join(secrets.choice(READABLE_CHARACTERS) for _ in range(JOIN_CODE_LENGTH))


def clean_join_code(typed_code: str) -> str:
    """What people type, made comparable: "k7m pq2 " becomes "K7MPQ2"."""
    return typed_code.replace(" ", "").replace("-", "").upper()
