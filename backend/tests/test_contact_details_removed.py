"""Checks that emails, links, handles and phone numbers are removed before writing reaches the language model or a judge."""

from app.about.answer_text import remove_contact_details  # contact detail removal


def test_contact_details_never_reach_the_language_model_or_judge() -> None:
    cleaned = remove_contact_details("Mail jo@umich.edu, see https://jo.dev or @jo_dev, call +1 (734) 555-0100.")  # one of each kind
    assert "umich" not in cleaned and "jo.dev" not in cleaned and "@jo_dev" not in cleaned and "555" not in cleaned  # all gone
