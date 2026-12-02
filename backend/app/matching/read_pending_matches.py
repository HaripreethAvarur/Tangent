"""Reads a user's pending matches, keeping only what may be shown before both people say yes."""

from datetime import datetime, timedelta, UTC  # to hide matches nobody answered in time

from sqlalchemy import and_, or_, select  # building blocks for the query

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.match_reason_table import match_reasons_table  # how each match came about
from app.database.tables.match_table import matches_table  # where matches live
from app.profile.read_profile import split_interest_tags  # to count the shared tags
from app.settings import PENDING_MATCH_EXPIRES_SECONDS  # 120 seconds


def read_pending_matches(user_id: int) -> list[dict]:
    """Return [{id, distance_bucket, number_of_shared_tags, matched_by}] for matches still waiting for my answer.
    Deliberately no name, email, user id or tags: those are only revealed after both say yes."""
    expiry_cutoff = datetime.now(UTC) - timedelta(seconds=PENDING_MATCH_EXPIRES_SECONDS)
    my_waiting_match = or_(  # I am in the pair and have not answered yet
        and_(matches_table.c.first_user_id == user_id, matches_table.c.first_user_answer == "waiting"),
        and_(matches_table.c.second_user_id == user_id, matches_table.c.second_user_answer == "waiting"),
    )
    pending_query = select(matches_table, match_reasons_table.c.matched_by).outerjoin(
        match_reasons_table, match_reasons_table.c.match_id == matches_table.c.id).where(
        my_waiting_match,
        matches_table.c.status == "pending",
        matches_table.c.created_at >= expiry_cutoff,  # older ones are about to expire
    ).order_by(matches_table.c.id)
    with database_engine.connect() as connection:  # read only
        match_rows = list(connection.execute(pending_query))
    return [
        {"id": match_row.id, "distance_bucket": match_row.distance_bucket,
         "number_of_shared_tags": len(split_interest_tags(match_row.shared_tags)),
         "matched_by": match_row.matched_by or "interests"}  # how, never why: the reason waits for both yeses
        for match_row in match_rows
    ]
