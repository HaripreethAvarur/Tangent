"""Creates any demo person who does not exist yet: an account nobody can log in to, with interests,
written answers (matched by meaning) and, on campus, a short matching distance so each building buzzes on its own."""

import secrets  # a random password that is never stored or shown
from datetime import UTC, datetime  # to stamp the new account

from sqlalchemy import insert, select  # the SQL commands we need

from app.about.save_answers import save_answers, work_out_meaning  # answers and their meaning
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.demo_person_table import demo_people_table  # which accounts are demo people
from app.database.tables.user_table import users_table  # accounts
from app.demo.personas import PERSONAS, is_event_persona  # the personalities
from app.login.password_hashing import hash_password  # stored as a hash, like everyone else's
from app.preferences.matching_preferences import DEFAULT_PREFERENCES, save_preferences  # matching distance
from app.settings import DEMO_CAMPUS_RADIUS_METERS, DEMO_NAME_SUFFIX  # 120 m, " (demo)"


def demo_user_ids() -> dict[str, int]:
    """{persona key: user id} for every demo person that exists."""
    with database_engine.connect() as connection:
        return {row.persona_key: row.user_id for row in connection.execute(select(demo_people_table))}


def create_demo_person(persona: dict) -> int:
    """Create one demo person and return their user id."""
    with database_engine.begin() as connection:  # the account and its demo marker together
        user_id = connection.execute(insert(users_table).values(
            email=f"{persona['key']}@demo.tangent.example", first_name=persona["first_name"] + DEMO_NAME_SUFFIX,
            password_hash=hash_password(secrets.token_urlsafe(24)),  # nobody knows it, so nobody can log in
            interest_tags=",".join(persona["tags"]), created_at=datetime.now(UTC))).inserted_primary_key[0]
        connection.execute(insert(demo_people_table).values(user_id=user_id, persona_key=persona["key"]))
    save_answers(user_id, persona["answers"])
    work_out_meaning(user_id)  # so they can match by what they wrote, not only by tags
    if not is_event_persona(persona):  # on campus: only buzz people at this building
        save_preferences(user_id, {**DEFAULT_PREFERENCES, "radius_meters": DEMO_CAMPUS_RADIUS_METERS})
    return user_id


def ensure_demo_people() -> dict[str, int]:
    """Make sure every persona has an account (for example after all accounts were deleted). Returns their ids."""
    user_ids = demo_user_ids()
    for persona in PERSONAS:
        if persona["key"] not in user_ids:
            user_ids[persona["key"]] = create_demo_person(persona)
    return user_ids
