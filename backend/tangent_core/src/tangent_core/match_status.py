"""The allowed states of a match and the only moves between them (a tiny state machine).

    pending --both yes--> connected
    pending --any no----> declined
    pending --120 s-----> expired
connected, declined and expired are final: nothing moves out of them."""

WAITING, YES, NO = "waiting", "yes", "no"  # the three possible answers of one person
PENDING, CONNECTED, DECLINED, EXPIRED = "pending", "connected", "declined", "expired"  # match states

ALLOWED_MOVES: dict[str, set[str]] = {
    PENDING: {CONNECTED, DECLINED, EXPIRED},  # only a pending match can change
    CONNECTED: set(),  # final
    DECLINED: set(),  # final
    EXPIRED: set(),  # final
}


def can_move(current_status: str, new_status: str) -> bool:
    """True if the state machine allows going from current_status to new_status."""
    return new_status in ALLOWED_MOVES[current_status]


def status_after_answers(first_user_answer: str, second_user_answer: str) -> str:
    """Work out the match status from both answers. One no is enough to decline."""
    if NO in (first_user_answer, second_user_answer):  # either person said no
        return DECLINED
    if first_user_answer == YES and second_user_answer == YES:  # both said yes
        return CONNECTED
    return PENDING  # still waiting for at least one person
