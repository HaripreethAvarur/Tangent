"""Records one person's yes or no on a match and moves the match to its new state."""

from sqlalchemy import select, update  # the SQL commands we need

from app.consent.expire_old_matches import expire_old_matches  # too-late answers must not count
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.match_table import matches_table  # where matches live
from tangent_core.match_status import PENDING, WAITING, status_after_answers  # the state machine


def answer_match(user_id: int, match_id: int, answer: str) -> str:
    """Save my answer ("yes" or "no") and return the match's new status.
    Raises LookupError if the match does not exist or is not mine,
    and ValueError if it can no longer be answered."""
    expire_old_matches()  # a match older than 120 s becomes expired before we look at it
    with database_engine.begin() as connection:  # one transaction: read, check, write
        match_query = select(matches_table).where(matches_table.c.id == match_id).with_for_update()  # lock the row
        match_row = connection.execute(match_query).first()
        if match_row is None or user_id not in (match_row.first_user_id, match_row.second_user_id):
            raise LookupError("No such match")  # same message for both, so nobody can probe other people's matches
        if match_row.status != PENDING:
            raise ValueError(f"This match is already {match_row.status}")  # connected, declined or expired
        i_am_first_user = user_id == match_row.first_user_id  # which of the two answer columns is mine
        if (match_row.first_user_answer if i_am_first_user else match_row.second_user_answer) != WAITING:
            raise ValueError("You already answered this match")
        first_user_answer = answer if i_am_first_user else match_row.first_user_answer
        second_user_answer = match_row.second_user_answer if i_am_first_user else answer
        new_status = status_after_answers(first_user_answer, second_user_answer)
        connection.execute(update(matches_table).where(matches_table.c.id == match_id).values(
            first_user_answer=first_user_answer, second_user_answer=second_user_answer, status=new_status))
    return new_status
