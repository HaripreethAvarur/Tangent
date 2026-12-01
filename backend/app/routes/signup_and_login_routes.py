"""POST /signup and POST /login (both answer with a login token) and POST /logout."""

from fastapi import APIRouter, Depends, Header, HTTPException  # route group, dependencies, headers, errors

from app.accounts.check_login import find_user_id_by_login  # email plus password to user id
from app.accounts.create_account import create_account  # makes the account row
from app.login.current_user import BEARER_PREFIX, current_user_id  # refuses requests without a valid token
from app.login.login_tokens import create_login_token, delete_login_token  # make and remove tokens
from app.request_and_response_shapes.signup_and_login_shapes import (  # request and response shapes
    LoginRequest,
    LoginTokenResponse,
    SignupRequest,
    looks_like_an_email,
)

signup_and_login_router = APIRouter()  # holds both routes


@signup_and_login_router.post("/signup")
def sign_up(signup_request: SignupRequest) -> LoginTokenResponse:
    """Create the account and log the new user in straight away."""
    if not looks_like_an_email(signup_request.email):  # catch typos like "hari@umich"
        raise HTTPException(status_code=400, detail="Please enter a valid email address")
    new_user_id = create_account(signup_request.email, signup_request.password, signup_request.first_name)
    if new_user_id is None:  # email already taken
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    return LoginTokenResponse(token=create_login_token(new_user_id))


@signup_and_login_router.post("/login")
def log_in(login_request: LoginRequest) -> LoginTokenResponse:
    """Check the email and password, then hand out a new token."""
    user_id = find_user_id_by_login(login_request.email, login_request.password)
    if user_id is None:  # unknown email or wrong password; we do not say which
        raise HTTPException(status_code=401, detail="Wrong email or password")
    return LoginTokenResponse(token=create_login_token(user_id))


@signup_and_login_router.post("/logout")
def log_out(authorization: str = Header(), user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Delete this phone's token on the server, so it stops working even if someone copied it."""
    delete_login_token(authorization.removeprefix(BEARER_PREFIX))  # current_user_id already checked it is valid
    return {"logged_out": True}
