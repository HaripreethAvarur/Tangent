"""Creates random login tokens and finds which user a token belongs to."""

import secrets  # cryptographically safe random tokens
from datetime import datetime, timedelta, timezone  # to stamp tokens and check their age

from sqlalchemy import delete, insert, select  # the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.login_token_table import login_tokens_table  # where tokens live
from app.settings import LOGIN_TOKEN_LIFETIME_DAYS  # 60 days


def create_login_token(user_id: int) -> str:
    """Make a new random token for this user, store it, and return it for the phone to keep."""
    new_token = secrets.token_urlsafe(32)  # about 43 characters, impossible to guess
    with database_engine.begin() as connection:  # commits at the end
        connection.execute(
            insert(login_tokens_table).values(
                token=new_token, user_id=user_id, created_at=datetime.now(timezone.utc)
            )
        )
    return new_token


def find_user_id_for_token(token: str) -> int | None:
    """Return the user id that owns this token, or None if the token is unknown or older than 60 days."""
    oldest_allowed = datetime.now(timezone.utc) - timedelta(days=LOGIN_TOKEN_LIFETIME_DAYS)
    with database_engine.connect() as connection:  # read only
        query = select(login_tokens_table.c.user_id).where(
            login_tokens_table.c.token == token, login_tokens_table.c.created_at >= oldest_allowed)
        return connection.execute(query).scalar()  # the single value, or None when no row matched


def delete_login_token(token: str) -> None:
    """Log out: the token stops working everywhere straight away."""
    with database_engine.begin() as connection:  # commits at the end
        connection.execute(delete(login_tokens_table).where(login_tokens_table.c.token == token))
