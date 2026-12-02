"""Remembers the AI judge's verdict for a pair, so it is asked at most once until either person edits their answers.
The judge is only consulted when the free language model already sees overlap, which also guards against manipulation."""

from datetime import UTC, datetime  # to stamp a judgement

from sqlalchemy import Connection, delete, insert, select  # query building blocks

from app.about.ai_judge import ask_ai_judge, judge_is_configured  # the optional judge
from app.database.tables.pair_judgement_table import pair_judgements_table  # remembered verdicts
from app.settings import AI_JUDGE_PREFILTER  # 0.2


def judged(connection: Connection, pair: tuple[int, int], fingerprints: str, texts: tuple[str, str],
           meaning_similarity: float) -> tuple[int, str] | None:
    """(score, reason) for this pair and these exact texts, from memory or a new question. None means "use similarity"."""
    if not judge_is_configured() or meaning_similarity < AI_JUDGE_PREFILTER:
        return None  # no judge, or no overlap in meaning: never ask (and never let the judge invent one)
    table = pair_judgements_table.c
    remembered = connection.execute(select(table.score, table.reason).where(
        table.first_user_id == pair[0], table.second_user_id == pair[1], table.fingerprints == fingerprints)).first()
    verdict = (remembered.score, remembered.reason) if remembered else ask_ai_judge(*texts)
    if verdict is None:
        return None  # the judge failed: fall back to similarity
    if not remembered:
        connection.execute(delete(pair_judgements_table).where(table.first_user_id == pair[0], table.second_user_id == pair[1]))
        connection.execute(insert(pair_judgements_table).values(first_user_id=pair[0], second_user_id=pair[1], fingerprints=fingerprints,
                                                                score=verdict[0], reason=verdict[1], created_at=datetime.now(UTC)))
    return verdict
