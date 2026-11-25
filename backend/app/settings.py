"""Reads every environment variable the backend uses, in one place.
Other files import these names instead of reading os.environ themselves."""

import os  # gives access to environment variables


def fix_postgres_address(database_address: str) -> str:
    """Hosts hand out postgres:// addresses, but SQLAlchemy with psycopg needs postgresql+psycopg://."""
    for old_prefix in ("postgres://", "postgresql://"):  # both forms appear in the wild
        if database_address.startswith(old_prefix):  # only rewrite the start of the address
            return "postgresql+psycopg://" + database_address[len(old_prefix):]  # swap the prefix
    return database_address  # SQLite and already-correct addresses are left alone


SERVER_HOST: str = "0.0.0.0"  # listen on every network card so a phone on the same Wi-Fi can reach us
SERVER_PORT: int = int(os.environ.get("PORT", "8000"))  # hosts like Render set PORT; locally we use 8000

# SQLite file unless the host gives us a PostgreSQL address.
DATABASE_URL: str = fix_postgres_address(os.environ.get("DATABASE_URL", "sqlite:///./tangent.db"))
# v2: load backend/.env automatically (python-dotenv); for now export variables in the shell.
