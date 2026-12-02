"""Prepares what someone wrote for matching: questions and answers together, with contact details removed,
so neither the language model nor an AI judge ever sees an email address, phone number, link or handle."""

import hashlib  # a short fingerprint of the text
import re  # finding contact details

from app.about.about_questions import ABOUT_QUESTIONS  # the questions, in order

CONTACT_DETAILS = re.compile(r"\S+@\S+|https?://\S+|www\.\S+|@\w+|\+?\d[\d\s().-]{6,}\d")  # emails, links, handles, phone numbers


def remove_contact_details(text: str) -> str:
    return CONTACT_DETAILS.sub("[removed]", text)


def text_for_meaning(answers: dict[str, str]) -> str:
    """Only the answers, for the language model. Questions are left out: two people answering the same question
    would otherwise look similar just because of the shared question wording."""
    return "\n".join(remove_contact_details(text.strip()) for text in answers.values() if text.strip())


def text_for_matching(answers: dict[str, str]) -> str:
    """"Question: answer" lines for every answered question, contact details removed. What the AI judge reads."""
    lines = [f"{question['question']} {remove_contact_details(answers[question['key']].strip())}"
             for question in ABOUT_QUESTIONS if answers.get(question["key"], "").strip()]
    return "\n".join(lines)


def fingerprint_of(text: str) -> str:
    """16 characters that change whenever the text changes, used to know when a judgement is out of date."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
