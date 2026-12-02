"""FastAPI dependency that reads "Authorization: Bearer <token>" and returns the logged-in user's id.
Any route that lists it as a parameter refuses requests without a valid token.
Using FastAPI's HTTPBearer also gives the /docs page an Authorize button, so routes can be tried there."""

from fastapi import Depends, HTTPException  # dependencies and error answers
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer  # the standard "Bearer token" reader

from app.login.login_tokens import find_user_id_for_token  # token to user id lookup

bearer_token_reader = HTTPBearer(auto_error=False)  # auto_error off: we answer missing tokens ourselves, with our wording


def current_login_token(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_token_reader)) -> str:
    """The token sent with this request, or 401 if there is none."""
    if credentials is None:  # no "Authorization: Bearer ..." header at all
        raise HTTPException(status_code=401, detail="Please log in first")
    return credentials.credentials  # the token itself, without "Bearer "


def current_user_id(token: str = Depends(current_login_token)) -> int:
    """Return the id of the user making this request, or answer 401 if they are not logged in."""
    user_id = find_user_id_for_token(token)  # look it up in the database
    if user_id is None:  # never issued, logged out, older than 60 days, or the database was reset
        raise HTTPException(status_code=401, detail="Your login is no longer valid, please log in again")
    return user_id
