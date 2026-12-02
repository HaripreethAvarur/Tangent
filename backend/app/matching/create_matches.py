"""Runs after every location update: pairs this user with nearby people who share interests."""

from datetime import datetime, UTC  # to stamp when the match was made

from sqlalchemy import Connection, insert, select  # an open connection and the SQL commands we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.match_table import matches_table  # where matches are stored
from app.database.tables.user_table import users_table  # where interest tags live
from app.events.current_event import current_event_ids  # campus mode or which event
from app.interests.interest_tag_list import INTEREST_TAGS  # gives shared tags a fixed order
from app.matching.pair_cooldown import ordered_pair, pair_was_matched_recently  # once per 24 hours
from app.profile.read_profile import split_interest_tags  # "music,chess" to ["music", "chess"]
from app.safety.blocks import blocked_user_ids  # blocked pairs never match
from app.proximity.nearby_users import find_nearby_users  # fresh positions within the radius
from app.settings import EVENT_RADIUS_METERS, MINIMUM_JACCARD_SIMILARITY, NEARBY_RADIUS_METERS  # 500 m, 0.1, 200 m
from tangent_core.jaccard_similarity import jaccard_similarity  # tag overlap score
from tangent_core.distance_bucket import distance_bucket  # exact meters to a rough label


def read_tags_of_users(connection: Connection, user_ids: list[int]) -> dict[int, set[str]]:
    """Everyone's interest tags in one query, as {user_id: {tags}}."""
    tag_rows = connection.execute(select(users_table.c.id, users_table.c.interest_tags).where(users_table.c.id.in_(user_ids)))
    return {tag_row.id: set(split_interest_tags(tag_row.interest_tags or "")) for tag_row in tag_rows}


def create_matches(user_id: int, latitude: float, longitude: float) -> int:
    """Create a pending match with every suitable nearby user and return how many were created.
    In an event, only fellow attendees within the venue radius count; otherwise only campus users nearby."""
    with database_engine.connect() as connection:
        my_event_id = current_event_ids(connection, [user_id])[user_id]  # None means campus mode
    radius_meters = EVENT_RADIUS_METERS if my_event_id is not None else NEARBY_RADIUS_METERS
    nearby_users = find_nearby_users(user_id, latitude, longitude, radius_meters)  # [(id, meters)]
    if not nearby_users:
        return 0  # the common case: nobody around, no further database work
    created_count = 0
    with database_engine.begin() as connection:  # one transaction for all checks and inserts
        event_of = current_event_ids(connection, [other_id for other_id, _ in nearby_users])
        blocked = blocked_user_ids(connection, user_id)  # either side blocked: never again
        nearby_users = [(other_id, meters) for other_id, meters in nearby_users if event_of[other_id] == my_event_id and other_id not in blocked]
        tags_by_user = read_tags_of_users(connection, [user_id] + [other_id for other_id, _ in nearby_users])
        my_tags = tags_by_user.get(user_id, set())
        for other_user_id, meters_apart in nearby_users:
            other_tags = tags_by_user.get(other_user_id, set())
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
                created_at=datetime.now(UTC),
            ))
            created_count += 1
    return created_count
