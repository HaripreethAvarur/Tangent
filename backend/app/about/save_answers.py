"""Saves what someone wrote, and afterwards works out its meaning with the language model."""

import json  # answers and meanings are stored as JSON text
from datetime import UTC, datetime  # to stamp the save

from sqlalchemy import delete, insert, select, update  # the SQL commands we need

from app.about.answer_text import fingerprint_of, pieces_for_meaning, text_for_matching  # texts for the model and the judge
from app.about.meaning_fingerprint import meaning_of  # the language model
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.about_answer_table import about_answers_table  # where answers live


def read_answers(user_id: int) -> dict[str, str]:
    """My answers by question key; empty if I never wrote any."""
    with database_engine.connect() as connection:
        stored = connection.execute(select(about_answers_table.c.answers).where(about_answers_table.c.user_id == user_id)).scalar()
    return json.loads(stored) if stored else {}


def save_answers(user_id: int, answers: dict[str, str]) -> None:
    """Replace my answers. Writing nothing at all removes them, so matching goes back to tags only."""
    cleaned = {key: text.strip() for key, text in answers.items() if text.strip()}
    with database_engine.begin() as connection:
        connection.execute(delete(about_answers_table).where(about_answers_table.c.user_id == user_id))
        if cleaned:  # the meaning is worked out after the answer is sent, see work_out_meaning
            connection.execute(insert(about_answers_table).values(
                user_id=user_id, answers=json.dumps(cleaned), fingerprint=fingerprint_of(text_for_matching(cleaned)),
                meaning=None, updated_at=datetime.now(UTC)))


def work_out_meaning(user_id: int) -> None:
    """Run the language model on my answers and store the result. Runs after the save has been confirmed."""
    answers = read_answers(user_id)
    if not answers:
        return
    meaning = meaning_of(pieces_for_meaning(answers))  # answers only, never the shared question wording
    if meaning is not None:
        with database_engine.begin() as connection:
            connection.execute(update(about_answers_table).where(about_answers_table.c.user_id == user_id)
                               .values(meaning=json.dumps(meaning)))
