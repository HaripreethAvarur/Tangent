"""Checks consent end to end through the API: answering, connecting, declining and who may see what.
Each test uses its own far-away coordinates so users from different tests never meet."""

from signup_helper import answer, connected_matches, matched_pair, pending_matches, sign_up_with_tags


def test_yes_plus_yes_connects_and_reveals_first_names() -> None:
    hari, sam, match_id = matched_pair(40.0)
    assert answer(hari, match_id, "yes").json() == {"status": "pending"}  # waiting for Sam
    assert connected_matches(hari) == []  # nothing revealed after only one yes
    assert answer(sam, match_id, "yes").json() == {"status": "connected"}
    assert connected_matches(hari) == [{"id": match_id, "other_first_name": "Sam", "shared_tags": ["music"],
                                        "friend_status": "none", "last_message": None, "unread_count": 0,
                                        "why_you_might_click": None}]  # not friends yet
    assert connected_matches(sam)[0]["other_first_name"] == "Hari"  # each sees the other's name


def test_any_no_declines_and_reveals_nothing() -> None:
    hari, sam, match_id = matched_pair(41.0)
    answer(hari, match_id, "yes")
    assert answer(sam, match_id, "no").json() == {"status": "declined"}
    assert connected_matches(hari) == [] and connected_matches(sam) == []  # no names for anyone
    assert pending_matches(hari) == []  # the buzz is gone too


def test_cannot_answer_twice_or_after_decision() -> None:
    hari, sam, match_id = matched_pair(42.0)
    answer(hari, match_id, "yes")
    assert answer(hari, match_id, "no").status_code == 409  # no changing your mind
    answer(sam, match_id, "yes")
    assert answer(sam, match_id, "no").status_code == 409  # already connected


def test_cannot_answer_or_see_someone_elses_match() -> None:
    hari, sam, match_id = matched_pair(43.0)
    stranger = sign_up_with_tags("Stranger", ["music"])  # far away, not part of the match
    assert answer(stranger, match_id, "yes").status_code == 404  # looks like it does not exist
    answer(hari, match_id, "yes")
    answer(sam, match_id, "yes")
    assert connected_matches(stranger) == []  # names stay between the two people
    assert answer(hari, 999_999, "yes").status_code == 404  # a match id that does not exist
