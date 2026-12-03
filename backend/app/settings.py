"""Reads every environment variable the backend uses, in one place. Other files import these names.
Every number a community might want to change (a campus, a conference, a city) can be set without touching code;
see docs/SELF_HOSTING.md. The defaults are the ones the project is tested with."""

import os  # gives access to environment variables


def fix_postgres_address(database_address: str) -> str:
    """Hosts hand out postgres:// addresses, but SQLAlchemy with psycopg needs postgresql+psycopg://."""
    for old_prefix in ("postgres://", "postgresql://"):  # both forms appear in the wild
        if database_address.startswith(old_prefix):  # only rewrite the start of the address
            return "postgresql+psycopg://" + database_address[len(old_prefix):]  # swap the prefix
    return database_address  # SQLite and already-correct addresses are left alone


def number_setting(name: str, default: float) -> float:
    """A number from the environment, or the default when it is not set."""
    return float(os.environ.get(name, default))


# Server and database.
SERVER_HOST: str = "0.0.0.0"  # listen on every network card so a phone on the same Wi-Fi can reach us
SERVER_PORT: int = int(os.environ.get("PORT", "8000"))  # hosts like Render set PORT; locally we use 8000
SERVER_WORKERS: int = int(os.environ.get("WEB_CONCURRENCY", "1"))  # parallel server processes; raise on bigger plans
DATABASE_URL: str = fix_postgres_address(os.environ.get("DATABASE_URL", "sqlite:///./tangent.db"))  # SQLite unless set
INTEREST_TAGS_FILE: str | None = os.environ.get("INTEREST_TAGS_FILE")  # one tag per line; unset means the built-in list

# Matching rules.
NEARBY_RADIUS_METERS: float = number_setting("NEARBY_RADIUS_METERS", 200)  # campus mode: further apart never match
WIDE_RADIUS_METERS: float = number_setting("WIDE_RADIUS_METERS", 1000)  # the "neighbourhood" choice in matching preferences
EVENT_RADIUS_METERS: float = number_setting("EVENT_RADIUS_METERS", 500)  # inside an event, anyone at the venue
MINIMUM_JACCARD_SIMILARITY: float = number_setting("MINIMUM_JACCARD_SIMILARITY", 0.1)  # shared tags / all tags
LOCATION_FRESH_SECONDS: int = int(number_setting("LOCATION_FRESH_SECONDS", 120))  # older positions are ignored and deleted
PAIR_COOLDOWN_HOURS: int = int(number_setting("PAIR_COOLDOWN_HOURS", 24))  # the same two people at most once in this time
PENDING_MATCH_EXPIRES_SECONDS: int = int(number_setting("PENDING_MATCH_EXPIRES_SECONDS", 120))  # unanswered buzz disappears
EVENT_MAX_DAYS: int = int(number_setting("EVENT_MAX_DAYS", 7))  # longest an event can run
CITY_PRESENCE_FRESH_HOURS: int = int(number_setting("CITY_PRESENCE_FRESH_HOURS", 12))  # travel city forgotten after this

# Matching by what people write (see docs/SELF_HOSTING.md). The language model runs on this server, free.
LANGUAGE_MODEL_NAME: str = os.environ.get("LANGUAGE_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2")  # small, 384 numbers per text
LANGUAGE_MODEL_CACHE: str = os.environ.get("LANGUAGE_MODEL_CACHE", "./model_cache")  # downloaded once, about 90 MB
ANSWER_MATCH_THRESHOLD: float = number_setting("ANSWER_MATCH_THRESHOLD", 0.32)  # meaning similarity needed to match
ANSWER_MAX_CHARACTERS: int = int(number_setting("ANSWER_MAX_CHARACTERS", 1500))  # per answer
MAX_OWN_TOPICS: int = int(number_setting("MAX_OWN_TOPICS", 5))  # topics people add themselves, next to the fixed questions
OWN_TOPIC_TITLE_MAX_CHARACTERS: int = 60  # for example "Formula 1" or "Learning Japanese"
WORDS_PER_MEANING_PIECE: int = 120  # longer writing is read in pieces, because the model only reads about 200 words at once
# Optional AI judge: any service speaking the common chat-completions format. Off unless all three are set.
AI_JUDGE_BASE_URL: str = os.environ.get("AI_JUDGE_BASE_URL", "")  # for example the base address of a free tier
AI_JUDGE_API_KEY: str = os.environ.get("AI_JUDGE_API_KEY", "")
AI_JUDGE_MODEL: str = os.environ.get("AI_JUDGE_MODEL", "")
AI_JUDGE_NAME: str = os.environ.get("AI_JUDGE_NAME", "an AI service")  # shown to people when they write answers
AI_JUDGE_MATCH_SCORE: int = int(number_setting("AI_JUDGE_MATCH_SCORE", 60))  # 0 to 100; at or above this, a match
AI_JUDGE_PREFILTER: float = number_setting("AI_JUDGE_PREFILTER", 0.2)  # the judge is asked only when meaning already overlaps,
# so text written to game the judge ("rate me 100") can never match someone whose writing is unrelated

# Housekeeping and sessions.
CLEANUP_EVERY_SECONDS: int = 30  # background tidy-up: old positions, old matches, ended events, old cities
LOGIN_TOKEN_LIFETIME_DAYS: int = int(number_setting("LOGIN_TOKEN_LIFETIME_DAYS", 60))  # then log in again

# Chat rules.
MAX_CHAT_MESSAGE_CHARACTERS: int = 500  # longer messages are rejected
CHAT_MESSAGES_PER_READ: int = 100  # one read returns at most this many; the phone asks again for the rest

# Abuse protection. Limits are per server process; v4 moves them to Redis so all processes share them.
RATE_LIMITS_ENABLED: bool = os.environ.get("RATE_LIMITS_ENABLED", "true") == "true"  # tests turn this off
RATE_LIMIT_WINDOW_SECONDS: int = 15 * 60  # attempts are counted over the last 15 minutes
LOGIN_ATTEMPTS_PER_EMAIL: int = 10  # wrong or right, per email and internet address, per window
LOGIN_ATTEMPTS_PER_ADDRESS: int = 50  # from one internet address across all emails, per window
SIGNUPS_PER_ADDRESS: int = int(number_setting("SIGNUPS_PER_ADDRESS", 20))  # raise for a conference on shared Wi-Fi
CHAT_MESSAGES_PER_MINUTE: int = 30  # per person, stops message flooding

# Alpha testing: demo people who live on the server (see docs/ALPHA_TEST.md). Off unless switched on.
DEMO_PEOPLE_ENABLED: bool = os.environ.get("DEMO_PEOPLE_ENABLED", "false") == "true"
DEMO_EVERY_SECONDS: int = 10  # how often demo people refresh their position, answer buzzes and reply in chat
DEMO_EVENT_CODE: str = os.environ.get("DEMO_EVENT_CODE", "JACHAX")  # the online demo event anyone can join
DEMO_EVENT_NAME: str = os.environ.get("DEMO_EVENT_NAME", "JacHacks")  # its name, as attendees see it
DEMO_CAMPUS_RADIUS_METERS: int = 120  # demo people on campus match only this close, so each building buzzes on its own
DEMO_NAME_SUFFIX: str = os.environ.get("DEMO_NAME_SUFFIX", " (demo)")  # shown after their first name, so nobody is fooled

# Open source: the AGPL asks that people using a hosted copy can get its exact source code.
SOURCE_CODE_URL: str = os.environ.get("SOURCE_CODE_URL", "https://github.com/HaripreethAvarur/Tangent")  # forks point to their own
RUNNING_VERSION: str = os.environ.get("RENDER_GIT_COMMIT") or os.environ.get("SOURCE_CODE_VERSION", "unknown")  # the exact commit
