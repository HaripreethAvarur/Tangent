"""Reporting: records why someone was reported, for the maintainers to review, and blocks them straight away."""

from datetime import UTC, datetime  # to stamp the report

from sqlalchemy import insert  # the SQL command we need

from app.database.connection import database_engine  # the shared database engine
from app.database.tables.report_table import reports_table  # where reports live
from app.friends.friendship_lookup import other_person_in_connection  # the other person of a connection
from app.safety.blocks import block_person  # a report always blocks

REPORT_REASONS = ["harassment", "inappropriate messages", "fake profile", "spam", "felt unsafe", "other"]  # shown in the app


def report_connection(user_id: int, connection_id: int, reason: str, details: str) -> None:
    """Save a report about the other person of my connection and block them, in one transaction.
    Raises LookupError if it is not my connection."""
    with database_engine.begin() as connection:
        reported_user_id = other_person_in_connection(connection, user_id, connection_id)
        connection.execute(insert(reports_table).values(
            reporter_user_id=user_id, reported_user_id=reported_user_id, reason=reason, details=details, created_at=datetime.now(UTC)))
        block_person(connection, user_id, reported_user_id)  # nobody should have to keep seeing someone they reported
