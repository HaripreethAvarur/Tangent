"""FastAPI dependency that reads "Authorization: Bearer <token>" and returns the logged-in user's id.
Any route that lists it as a parameter refuses requests without a valid token."""

from fastapi import Header, HTTPException  # Header reads a request header; HTTPException sends an error

from app.login.login_tokens import find_user_id_for_token  # token to user id lookup

BEARER_PREFIX = "Bearer "  # the standard way to send a token in the Authorization header


def current_user_id(authorization: str | None = Header(default=None)) -> int:
    """Return the id of the user making this request, or answer 401 if they are not logged in."""
    if authorization is None or not authorization.startswith(BEARER_PREFIX):  # no token sent at all
        raise HTTPException(status_code=401, detail="Please log in first")
    token = authorization.removeprefix(BEARER_PREFIX)  # keep only the token itself
    user_id = find_user_id_for_token(token)  # look it up in the database
    if user_id is None:  # token was never issued, or the database was reset
        raise HTTPException(status_code=401, detail="Your login is no longer valid, please log in again")
    return user_id
