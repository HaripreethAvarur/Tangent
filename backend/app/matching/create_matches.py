"""Runs after every location update: pairs this user with nearby people who share interests."""

from datetime import datetime, timezone  # to stamp when the match was made

from sqlalchemy import Connection, insert, select  # an open connection and the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.match_table import matches_table  # where matches are stored
from app.database.tables.user_table import users_table  # where interest tags live
from app.interests.interest_tag_list import INTEREST_TAGS  # gives shared tags a fixed order
from app.matching.jaccard_similarity import jaccard_similarity  # tag overlap score
from app.matching.pair_cooldown import ordered_pair, pair_was_matched_recently  # once per 24 hours
from app.profile.read_profile import split_interest_tags  # "music,chess" to ["music", "chess"]
from app.proximity.distance_bucket import distance_bucket  # exact meters to a rough label
from app.proximity.nearby_users import find_nearby_users  # fresh positions within 200 m
from app.settings import MINIMUM_JACCARD_SIMILARITY  # 0.1


def read_tags(connection: Connection, user_id: int) -> set[str]:
    """One user's interest tags as a set."""
    stored_tags = connection.execute(select(users_table.c.interest_tags).where(users_table.c.id == user_id)).scalar()
    return set(split_interest_tags(stored_tags or ""))  # a user with no row or no tags has an empty set


def create_matches(user_id: int, latitude: float, longitude: float) -> int:
    """Create a pending match with every suitable nearby user and return how many were created."""
    nearby_users = find_nearby_users(user_id, latitude, longitude)  # [(other_user_id, meters), ...]
    created_count = 0
    with database_engine.begin() as connection:  # one transaction for all checks and inserts
        my_tags = read_tags(connection, user_id)
        for other_user_id, meters_apart in nearby_users:
            other_tags = read_tags(connection, other_user_id)
            shared_tags = [tag for tag in INTEREST_TAGS if tag in my_tags and tag in other_tags]
            if not shared_tags or jaccard_similarity(my_tags, other_tags) < MINIMUM_JACCARD_SIMILARITY:
                continue  # not enough in common
            if pair_was_matched_recently(connection, user_id, other_user_id):
                continue  # already buzzed in the last 24 hours
            smaller_user_id, larger_user_id = ordered_pair(user_id, other_user_id)
            connection.execute(insert(matches_table).values(
                first_user_id=smaller_user_id, second_user_id=larger_user_id,
                shared_tags=",".join(shared_tags), distance_bucket=distance_bucket(meters_apart),
                first_user_answer="waiting", second_user_answer="waiting", status="pending",
                created_at=datetime.now(timezone.utc),
            ))
            created_count += 1
    return created_count
    # v2: a unique rule in the database so two simultaneous updates can never create the same match twice.
