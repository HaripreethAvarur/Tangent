"""Checks the Jaccard similarity of two tag sets."""

from tangent_core.jaccard_similarity import jaccard_similarity  # the function under test


def test_identical_tags_score_one() -> None:
    assert jaccard_similarity({"music", "chess"}, {"chess", "music"}) == 1.0  # order does not matter


def test_no_shared_tags_score_zero() -> None:
    assert jaccard_similarity({"music"}, {"chess"}) == 0.0


def test_partial_overlap() -> None:
    """The demo pair: Hari likes music and AI, Sam likes music and chess. 1 shared out of 3 in total."""
    assert jaccard_similarity({"music", "AI and machine learning"}, {"music", "chess"}) == 1 / 3


def test_empty_tags_score_zero() -> None:
    """Nobody has tags: no crash from dividing by zero."""
    assert jaccard_similarity(set(), set()) == 0.0
