"""Runs after every location update: pairs this user with nearby people who share interests,
either through interest tags or through what both wrote in their own words."""

from datetime import UTC, datetime  # to stamp when the match was made

from sqlalchemy import Connection, insert, select  # an open connection and the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.match_reason_table import match_reasons_table  # how each match came about
from app.database.tables.match_table import matches_table  # where matches are stored
from app.database.tables.user_table import users_table  # where interest tags live
from app.matching.eligible_partners import eligible_partners, search_radius  # event, blocks, quiet hours, distance
from app.matching.match_decision import answers_of_users, decide  # tags, or meaning of what both wrote
from app.matching.pair_cooldown import ordered_pair, pair_was_matched_recently  # once per 24 hours
from app.profile.read_profile import split_interest_tags  # "music,chess" to ["music", "chess"]
from app.proximity.nearby_users import find_nearby_users  # fresh positions within the radius
from tangent_core.distance_bucket import distance_bucket  # exact meters to a rough label


def read_tags_of_users(connection: Connection, user_ids: list[int]) -> dict[int, set[str]]:
    """Everyone's interest tags in one query, as {user_id: {tags}}."""
    tag_rows = connection.execute(select(users_table.c.id, users_table.c.interest_tags).where(users_table.c.id.in_(user_ids)))
    return {tag_row.id: set(split_interest_tags(tag_row.interest_tags or "")) for tag_row in tag_rows}


def create_matches(user_id: int, latitude: float, longitude: float) -> int:
    """Create a pending match with every suitable nearby user and return how many were created.
    Who may be matched (event, blocks, quiet hours, distance) is in eligible_partners.py; whether they match is in match_decision.py."""
    with database_engine.connect() as connection:
        my_event_id, radius_meters = search_radius(connection, user_id)  # venue radius, or my chosen distance
    nearby_users = find_nearby_users(user_id, latitude, longitude, radius_meters)  # [(id, meters)]
    if not nearby_users:
        return 0  # the common case: nobody around, no further database work
    created_count = 0
    with database_engine.begin() as connection:  # one transaction for all checks and inserts
        nearby_users = eligible_partners(connection, user_id, my_event_id, nearby_users)
        everyone = [user_id] + [other_id for other_id, _ in nearby_users]
        tags, answers = read_tags_of_users(connection, everyone), answers_of_users(connection, everyone)
        for other_user_id, meters_apart in nearby_users:
            if pair_was_matched_recently(connection, user_id, other_user_id):
                continue  # already buzzed in the last 24 hours (checked first, so the AI judge is not asked for nothing)
            decision = decide(connection, user_id, other_user_id, tags, answers)
            if decision is None:
                continue  # not enough in common
            shared_tags, matched_by, reason = decision
            smaller_user_id, larger_user_id = ordered_pair(user_id, other_user_id)
            new_match = connection.execute(insert(matches_table).values(
                first_user_id=smaller_user_id, second_user_id=larger_user_id,
                shared_tags=",".join(shared_tags), distance_bucket=distance_bucket(meters_apart),
                first_user_answer="waiting", second_user_answer="waiting", status="pending", created_at=datetime.now(UTC),
            ))
            connection.execute(insert(match_reasons_table).values(match_id=new_match.inserted_primary_key[0], matched_by=matched_by, reason=reason))
            created_count += 1
    return created_count
