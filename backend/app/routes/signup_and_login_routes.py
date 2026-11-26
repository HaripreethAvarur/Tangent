"""POST /signup and POST /login. Both answer with a login token."""

from fastapi import APIRouter, HTTPException  # route group and error answers

from app.accounts.check_login import find_user_id_by_login  # email plus password to user id
from app.accounts.create_account import create_account  # makes the account row
from app.login.login_tokens import create_login_token  # makes the random token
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
