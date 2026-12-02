"""Checks matching end to end through the API. Each test uses its own far-away spot on Earth,
so users from different tests are never near each other."""

from signup_helper import pending_matches, send_location, sign_up_with_tags  # shared test steps


def test_nearby_users_with_a_shared_tag_are_matched() -> None:
    """Hari and Sam 30 m apart, sharing music: both see one pending match within 50 m."""
    hari = sign_up_with_tags("Hari", ["music", "AI and machine learning"])
    sam = sign_up_with_tags("Sam", ["music", "chess"])
    send_location(hari, 30.0, 30.0)
    send_location(sam, 30.00027, 30.0)  # about 30 m north
    assert pending_matches(hari) == pending_matches(sam)  # the same single match for both
    assert pending_matches(hari)[0]["distance_bucket"] == "within 50 m"
    assert pending_matches(hari)[0]["number_of_shared_tags"] == 1


def test_pending_match_never_reveals_who_it_is() -> None:
    """Before consent the answer has only id, distance bucket and count. No name, email or tags."""
    alex = sign_up_with_tags("Alexandra", ["music"])
    blake = sign_up_with_tags("Blakesley", ["music"])
    send_location(alex, 31.0, 31.0)
    send_location(blake, 31.0001, 31.0)
    match = pending_matches(blake)[0]
    assert set(match.keys()) == {"id", "distance_bucket", "number_of_shared_tags", "matched_by"}  # nothing else
    assert "Alexandra" not in str(match) and "music" not in str(match) and "@" not in str(match)


def test_no_match_without_shared_tags_or_when_far_apart() -> None:
    """Different interests never match, and neither do people 300 m apart."""
    music_fan = sign_up_with_tags("Mia", ["music"])
    chess_fan = sign_up_with_tags("Carl", ["chess"])  # nothing in common with Mia
    far_music_fan = sign_up_with_tags("Fay", ["music"])
    send_location(music_fan, 32.0, 32.0)
    send_location(chess_fan, 32.0001, 32.0)  # close, but no shared tag
    send_location(far_music_fan, 32.0027, 32.0)  # shares music, but about 300 m away
    assert pending_matches(music_fan) == []


def test_same_pair_is_not_matched_twice_within_24_hours() -> None:
    """Sending positions again and again creates only one match for the same two people."""
    first = sign_up_with_tags("First", ["hiking"])
    second = sign_up_with_tags("Second", ["hiking"])
    for _ in range(3):  # three rounds of updates from both phones
        send_location(first, 33.0, 33.0)
        send_location(second, 33.0001, 33.0)
    assert len(pending_matches(first)) == 1
