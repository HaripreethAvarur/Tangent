"""Checks online events: attendees match wherever they are, with no distance shown; in-person events and
campus mode still need people to be near each other."""

from signup_helper import pending_matches, send_location, sign_up_with_tags, test_client


def event_pair(is_online: bool) -> tuple[dict[str, str], dict[str, str]]:
    """An organiser who creates an event and a guest who joins it with the code."""
    organiser, guest = sign_up_with_tags("Org", ["chess"]), sign_up_with_tags("Guest", ["chess"])
    event = test_client.post("/events", headers=organiser, json={"name": "Remote Summit", "is_online": is_online}).json()
    assert event["is_online"] is is_online
    joined = test_client.post("/events/join", headers=guest, json={"join_code": event["join_code"]}).json()
    assert joined["is_online"] is is_online and joined["attendee_count"] == 2
    return organiser, guest


def test_online_event_attendees_match_far_apart_without_a_distance() -> None:
    organiser, guest = event_pair(is_online=True)
    send_location(organiser, 40.0, -120.0)  # California
    send_location(guest, 42.0, -83.0)  # Michigan, about 3,000 km away
    buzz = pending_matches(guest)
    assert [match["distance_bucket"] for match in buzz] == ["at your online event"]


def test_in_person_event_attendees_far_apart_do_not_match() -> None:
    organiser, guest = event_pair(is_online=False)
    send_location(organiser, 41.0, -120.0)
    send_location(guest, 43.0, -83.0)
    assert pending_matches(guest) == []


def test_people_outside_an_online_event_never_match_its_attendees() -> None:
    organiser, _guest = event_pair(is_online=True)
    outsider = sign_up_with_tags("Out", ["chess"])
    send_location(organiser, 44.0, -100.0)
    send_location(outsider, 44.0001, -100.0)  # standing right next to an attendee
    assert pending_matches(outsider) == [] and pending_matches(organiser) == []
