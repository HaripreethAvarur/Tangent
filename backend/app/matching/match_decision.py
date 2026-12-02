"""Decides whether two nearby people match, and how: shared interest tags, or what both wrote in their own words.
Writing is matched by meaning (the language model on this server), refined by the optional AI judge."""

import json  # stored answers are JSON

from sqlalchemy import Connection, select  # query building blocks

from app.about.answer_text import text_for_matching  # what the judge reads
from app.about.meaning_fingerprint import similarity  # meaning similarity
from app.about.pair_judgements import judged  # the optional AI judge, remembered per pair
from app.database.tables.about_answer_table import about_answers_table  # what people wrote
from app.interests.interest_tag_list import INTEREST_TAGS  # gives shared tags a fixed order
from app.matching.pair_cooldown import ordered_pair  # smaller id first
from app.settings import AI_JUDGE_MATCH_SCORE, ANSWER_MATCH_THRESHOLD, MINIMUM_JACCARD_SIMILARITY  # rules
from tangent_core.jaccard_similarity import jaccard_similarity  # tag overlap


def answers_of_users(connection: Connection, user_ids: list[int]) -> dict:
    """{user_id: stored answers row} for everyone who wrote something."""
    return {row.user_id: row for row in connection.execute(select(about_answers_table).where(about_answers_table.c.user_id.in_(user_ids)))}


def decide(connection: Connection, user_id: int, other_id: int, tags: dict, answers: dict) -> tuple[list[str], str, str] | None:
    """(shared tags, matched by, reason) when the two match, else None."""
    shared_tags = [tag for tag in INTEREST_TAGS if tag in tags.get(user_id, set()) and tag in tags.get(other_id, set())]
    if shared_tags and jaccard_similarity(tags.get(user_id, set()), tags.get(other_id, set())) >= MINIMUM_JACCARD_SIMILARITY:
        return shared_tags, "interests", ""
    mine, theirs = answers.get(user_id), answers.get(other_id)
    if not (mine and theirs and mine.meaning and theirs.meaning):
        return None  # without both people's writing, only tags can match
    meaning_similarity = similarity(mine.meaning, theirs.meaning)
    pair = ordered_pair(user_id, other_id)
    rows = {user_id: mine, other_id: theirs}
    verdict = judged(connection, pair, rows[pair[0]].fingerprint + rows[pair[1]].fingerprint,
                     (text_for_matching(json.loads(rows[pair[0]].answers)), text_for_matching(json.loads(rows[pair[1]].answers))), meaning_similarity)
    if verdict is not None:
        return (shared_tags, "answers", verdict[1]) if verdict[0] >= AI_JUDGE_MATCH_SCORE else None
    return (shared_tags, "answers", "") if meaning_similarity >= ANSWER_MATCH_THRESHOLD else None
