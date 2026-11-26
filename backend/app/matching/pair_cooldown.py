"""Was this pair of users already matched in the last 24 hours? Then they must not be buzzed again."""

from datetime import datetime, timedelta, timezone  # to work out the cooldown cutoff

from sqlalchemy import Connection, select  # an open connection and the SELECT command

from app.database.tables.match_table import matches_table  # where matches live
from app.settings import PAIR_COOLDOWN_HOURS  # 24 hours


def ordered_pair(first_user_id: int, second_user_id: int) -> tuple[int, int]:
    """Smaller id first, so each pair of people has exactly one way to be written down."""
    return min(first_user_id, second_user_id), max(first_user_id, second_user_id)


def pair_was_matched_recently(connection: Connection, first_user_id: int, second_user_id: int) -> bool:
    """True if any match for this pair, in any status, was created within the cooldown window."""
    smaller_user_id, larger_user_id = ordered_pair(first_user_id, second_user_id)
    cooldown_cutoff = datetime.now(timezone.utc) - timedelta(hours=PAIR_COOLDOWN_HOURS)
    recent_match_query = select(matches_table.c.id).where(
        matches_table.c.first_user_id == smaller_user_id,
        matches_table.c.second_user_id == larger_user_id,
        matches_table.c.created_at >= cooldown_cutoff,  # only matches newer than 24 hours count
    )
    return connection.execute(recent_match_query).first() is not None
