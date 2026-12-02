"""Checks the match state machine: which answers lead to which state, and which moves are allowed."""

from tangent_core.match_status import (  # the state machine under test
    CONNECTED, DECLINED, EXPIRED, NO, PENDING, WAITING, YES, can_move, status_after_answers,
)


def test_both_yes_connects() -> None:
    assert status_after_answers(YES, YES) == CONNECTED


def test_any_no_declines() -> None:
    assert status_after_answers(NO, YES) == DECLINED
    assert status_after_answers(YES, NO) == DECLINED
    assert status_after_answers(NO, WAITING) == DECLINED  # no need to wait for the other person


def test_one_yes_keeps_waiting() -> None:
    assert status_after_answers(YES, WAITING) == PENDING
    assert status_after_answers(WAITING, WAITING) == PENDING


def test_only_pending_can_move() -> None:
    """Pending can become any final state; final states never change."""
    assert can_move(PENDING, CONNECTED) and can_move(PENDING, DECLINED) and can_move(PENDING, EXPIRED)
    assert not can_move(CONNECTED, DECLINED)  # a connection cannot be undone into declined
    assert not can_move(EXPIRED, CONNECTED)  # a late yes cannot revive an expired match
    assert not can_move(DECLINED, CONNECTED)
