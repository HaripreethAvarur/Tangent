"""Marks pending matches older than 120 seconds as expired. Runs whenever matches are read or answered."""

from datetime import datetime, timedelta, timezone  # to work out the cutoff time

from sqlalchemy import update  # the SQL command we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.match_table import matches_table  # where matches live
from app.settings import PENDING_MATCH_EXPIRES_SECONDS  # 120 seconds
from tangent_core.match_status import EXPIRED, PENDING  # state names


def expire_old_matches() -> int:
    """Move every pending match older than the time limit to expired, and return how many moved."""
    cutoff_time = datetime.now(timezone.utc) - timedelta(seconds=PENDING_MATCH_EXPIRES_SECONDS)
    with database_engine.begin() as connection:  # commits at the end
        update_result = connection.execute(
            update(matches_table)
            .where(matches_table.c.status == PENDING, matches_table.c.created_at < cutoff_time)
            .values(status=EXPIRED)  # pending to expired is an allowed move
        )
    return update_result.rowcount  # number of matches that just expired
    # v2: a scheduled job, so matches expire even when nobody is reading them.
