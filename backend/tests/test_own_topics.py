"""Checks topics people add themselves: limits are enforced, they are matched by meaning like the fixed questions,
and long writing is read in full, piece by piece."""

from app.about.answer_text import pieces_for_meaning, text_for_matching  # what the model and the judge read
from signup_helper import pending_matches, send_location, sign_up_with_tags, test_client


def put_about(headers: dict[str, str], answers: dict[str, str]) -> int:
    return test_client.put("/about", headers=headers, json={"answers": answers}).status_code


def test_own_topics_are_saved_returned_and_limited() -> None:
    headers = sign_up_with_tags("Topic", ["art"])
    assert put_about(headers, {"topic:Formula 1": "I watch every race.", "about_me": "Hi"}) == 200
    about = test_client.get("/about", headers=headers).json()
    assert about["answers"]["topic:Formula 1"] == "I watch every race." and about["max_own_topics"] == 5
    assert put_about(headers, {f"topic:Topic {number}": "x" for number in range(6)}) == 422  # six is one too many
    assert put_about(headers, {"topic:   ": "no title"}) == 422
    assert put_about(headers, {"topic:" + "x" * 61: "title too long"}) == 422


def test_an_own_topic_alone_can_make_a_match() -> None:
    racer, mechanic = sign_up_with_tags("Lewis", ["chess"]), sign_up_with_tags("Toto", ["film"])  # no shared tags
    put_about(racer, {"topic:Motorsport": "Formula 1 strategy, tyre choices and pit stops. I never miss a Grand Prix."})
    put_about(mechanic, {"topic:Racing cars": "I love F1 race weekends, qualifying laps and racing engineering."})
    send_location(racer, -86.5, 12.0)
    send_location(mechanic, -86.5001, 12.0)
    assert [match["matched_by"] for match in pending_matches(mechanic)] == ["answers"]


def test_long_writing_is_read_in_pieces_with_the_topic_title_and_no_contact_details() -> None:
    long_answer = " ".join(["word"] * 250) + " mail me at jo@umich.edu"
    pieces = pieces_for_meaning({"topic:Chess openings": long_answer})
    assert len(pieces) == 3 and pieces[0].startswith("Chess openings.")  # 120 + 120 + the rest
    assert "umich" not in " ".join(pieces) and "umich" not in text_for_matching({"topic:Chess": long_answer})
    assert text_for_matching({"topic:Chess": "Sicilian"}) == "Chess: Sicilian"
