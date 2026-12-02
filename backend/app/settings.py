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
SERVER_WORKERS: int = int(os.environ.get("WEB_CONCURRENCY", "1"))  # parallel server processes; raise on bigger plans

# SQLite file unless the host gives us a PostgreSQL address.
DATABASE_URL: str = fix_postgres_address(os.environ.get("DATABASE_URL", "sqlite:///./tangent.db"))
# v2: load backend/.env automatically (python-dotenv); for now export variables in the shell.

# Matching rules. Every number the matching uses lives here so it is easy to find and change.
NEARBY_RADIUS_METERS: float = 200  # people further apart than this never match (campus mode)
EVENT_RADIUS_METERS: float = 500  # inside an event, anyone at the venue can match
EVENT_MAX_DAYS: int = 7  # longest an event can run
CITY_PRESENCE_FRESH_HOURS: int = 12  # a reported city is forgotten after this without an update

# Chat rules.
MAX_CHAT_MESSAGE_CHARACTERS: int = 500  # longer messages are rejected
CHAT_MESSAGES_PER_READ: int = 100  # one read returns at most this many; the phone asks again for the rest

# Abuse protection. Limits are per server process; v4 moves them to Redis so all processes share them.
RATE_LIMITS_ENABLED: bool = os.environ.get("RATE_LIMITS_ENABLED", "true") == "true"  # tests turn this off
RATE_LIMIT_WINDOW_SECONDS: int = 15 * 60  # attempts are counted over the last 15 minutes
LOGIN_ATTEMPTS_PER_EMAIL: int = 10  # wrong or right, per email and internet address, per window
LOGIN_ATTEMPTS_PER_ADDRESS: int = 50  # from one internet address across all emails, per window
SIGNUPS_PER_ADDRESS: int = 20  # new accounts from one internet address per window
CHAT_MESSAGES_PER_MINUTE: int = 30  # per person, stops message flooding

# Open source: the AGPL asks that people using a hosted copy can get its source code.
SOURCE_CODE_URL: str = os.environ.get("SOURCE_CODE_URL", "https://github.com/HaripreethAvarur/Tangent")  # forks point to their own
LOCATION_FRESH_SECONDS: int = 120  # a position older than this is ignored and then deleted
MINIMUM_JACCARD_SIMILARITY: float = 0.1  # shared tags divided by all tags of both people
PAIR_COOLDOWN_HOURS: int = 24  # the same two people are matched at most once in this time
PENDING_MATCH_EXPIRES_SECONDS: int = 120  # a buzz nobody answered stops showing after this
CLEANUP_EVERY_SECONDS: int = 30  # background tidy-up: delete old positions, expire old matches
LOGIN_TOKEN_LIFETIME_DAYS: int = 60  # after this a phone has to log in again
