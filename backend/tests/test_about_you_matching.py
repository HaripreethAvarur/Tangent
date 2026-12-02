"""Checks matching by what people write: the free language model finds people who mean similar things even with
no interest tags in common, and nothing anyone wrote is ever shown to another person."""

from signup_helper import answer, connected_matches, pending_matches, send_location, sign_up_with_tags, test_client

ROBOTS = {"talk_for_hours": "I build small robots in my free time and want to start a hardware club on campus. Servo motors forever."}
TINKERER = {"working_on": "Electronics tinkerer: Arduino projects, soldering, maker spaces. Looking for people to hack on gadgets with."}
HIKING = {"about_me": "Weekend hiker and trail runner, planning to walk the Appalachian trail next summer."}


def person(name: str, tag: str, answers: dict[str, str]) -> dict[str, str]:
    """A user whose only interest tag is unique to them, so any match must come from what they wrote."""
    headers = sign_up_with_tags(name, [tag])
    assert test_client.put("/about", headers=headers, json={"answers": answers}).status_code == 200
    return headers


def test_people_who_write_about_similar_things_match_without_shared_tags() -> None:
    builder, tinkerer = person("Robin", "chess", ROBOTS), person("Tess", "film", TINKERER)
    send_location(builder, -80.0, 10.0)
    send_location(tinkerer, -80.0001, 10.0)
    buzz = pending_matches(tinkerer)
    assert [(match["matched_by"], match["number_of_shared_tags"]) for match in buzz] == [("answers", 0)]
    assert "robot" not in str(buzz).lower()  # the buzz never carries what anyone wrote
    for headers in (builder, tinkerer):
        answer(headers, buzz[0]["id"], "yes")
    revealed = connected_matches(tinkerer)[0]
    assert revealed["other_first_name"] == "Robin" and "robot" not in str(revealed).lower()  # answers stay private after a yes too


def test_unrelated_writing_does_not_match() -> None:
    builder, hiker = person("Rory", "cooking", ROBOTS), person("Hana", "gaming", HIKING)
    send_location(builder, -81.0, 10.0)
    send_location(hiker, -81.0001, 10.0)
    assert pending_matches(builder) == []


def test_answers_are_checked_kept_private_and_in_my_export() -> None:
    headers = sign_up_with_tags("Writer", ["art"])
    assert test_client.put("/about", headers=headers, json={"answers": {"made_up": "x"}}).status_code == 422
    assert test_client.put("/about", headers=headers, json={"answers": {"about_me": "x" * 1501}}).status_code == 422
    saved = test_client.put("/about", headers=headers, json={"answers": {"about_me": " I paint murals. "}}).json()
    assert saved["answers"] == {"about_me": "I paint murals."} and len(saved["questions"]) == 4
    assert saved["ai_service"] is None  # no outside AI configured: only this server reads the answers
    assert test_client.get("/account/export", headers=headers).json()["about_me_answers"] == {"about_me": "I paint murals."}
    test_client.put("/about", headers=headers, json={"answers": {}})  # writing nothing removes them
    assert test_client.get("/about", headers=headers).json()["answers"] == {}
