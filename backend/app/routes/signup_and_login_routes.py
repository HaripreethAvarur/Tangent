"""POST /signup and POST /login (both answer with a login token) and POST /logout."""

from fastapi import APIRouter, Depends, HTTPException, Request  # route group, dependencies, errors, the caller's address

from app.accounts.check_login import find_user_id_by_login  # email plus password to user id
from app.accounts.create_account import create_account  # makes the account row
from app.login.current_user import current_login_token, current_user_id  # refuses requests without a valid token
from app.login.login_tokens import create_login_token, delete_login_token  # make and remove tokens
from app.safety.rate_limit import require_allowance  # 429 after too many attempts
from app.settings import LOGIN_ATTEMPTS_PER_ADDRESS, LOGIN_ATTEMPTS_PER_EMAIL, RATE_LIMIT_WINDOW_SECONDS, SIGNUPS_PER_ADDRESS
from app.request_and_response_shapes.signup_and_login_shapes import (  # request and response shapes
    LoginRequest,
    LoginTokenResponse,
    SignupRequest,
    looks_like_an_email,
)

signup_and_login_router = APIRouter()  # holds both routes


@signup_and_login_router.post("/signup")
def sign_up(signup_request: SignupRequest, request: Request) -> LoginTokenResponse:
    """Create the account and log the new user in straight away. At most 20 sign ups per address per 15 minutes."""
    require_allowance(f"signup:{request.client.host}", SIGNUPS_PER_ADDRESS, RATE_LIMIT_WINDOW_SECONDS)
    if not looks_like_an_email(signup_request.email):  # catch typos like "hari@umich"
        raise HTTPException(status_code=400, detail="Please enter a valid email address")
    new_user_id = create_account(signup_request.email, signup_request.password, signup_request.first_name)
    if new_user_id is None:  # email already taken
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    return LoginTokenResponse(token=create_login_token(new_user_id))


@signup_and_login_router.post("/login")
def log_in(login_request: LoginRequest, request: Request) -> LoginTokenResponse:
    """Check the email and password, then hand out a new token. Limited, so passwords cannot be guessed at speed."""
    address = request.client.host  # the caller's internet address (real address behind Render's proxy, see main.py)
    require_allowance(f"login:{address}", LOGIN_ATTEMPTS_PER_ADDRESS, RATE_LIMIT_WINDOW_SECONDS)
    require_allowance(f"login:{address}:{login_request.email.strip().lower()}", LOGIN_ATTEMPTS_PER_EMAIL, RATE_LIMIT_WINDOW_SECONDS)
    user_id = find_user_id_by_login(login_request.email, login_request.password)
    if user_id is None:  # unknown email or wrong password; we do not say which
        raise HTTPException(status_code=401, detail="Wrong email or password")
    return LoginTokenResponse(token=create_login_token(user_id))


@signup_and_login_router.post("/logout")
def log_out(token: str = Depends(current_login_token), user_id: int = Depends(current_user_id)) -> dict[str, bool]:
    """Delete this phone's token on the server, so it stops working even if someone copied it."""
    delete_login_token(token)  # current_user_id already checked it is valid
    return {"logged_out": True}
