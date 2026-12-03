"""Prepares what someone wrote for matching, with contact details removed, so neither the language model nor an
AI judge ever sees an email address, phone number, link or handle. Covers the fixed questions and people's own topics."""

import hashlib  # a short fingerprint of the text
import re  # finding contact details

from app.about.about_questions import ABOUT_QUESTIONS, own_topic_title  # the questions, in order, and own topics
from app.settings import WORDS_PER_MEANING_PIECE  # about 120 words per piece

CONTACT_DETAILS = re.compile(r"\S+@\S+|https?://\S+|www\.\S+|@\w+|\+?\d[\d\s().-]{6,}\d")  # emails, links, handles, phone numbers


def remove_contact_details(text: str) -> str:
    return CONTACT_DETAILS.sub("[removed]", text)


def pieces_for_meaning(answers: dict[str, str]) -> list[str]:
    """What the language model reads: each answer on its own, long ones cut into pieces of about 120 words.
    The fixed questions are left out (everyone shares that wording), but a person's own topic title is kept."""
    pieces = []
    for key, text in answers.items():
        title = own_topic_title(key)
        words = remove_contact_details(f"{title}. {text}" if title else text).split()
        pieces += [" ".join(words[start:start + WORDS_PER_MEANING_PIECE]) for start in range(0, len(words), WORDS_PER_MEANING_PIECE)]
    return pieces


def text_for_matching(answers: dict[str, str]) -> str:
    """"Question: answer" lines for every answered question and own topic, contact details removed. What the AI judge reads."""
    lines = [f"{question['question']} {answers[question['key']].strip()}" for question in ABOUT_QUESTIONS if answers.get(question["key"], "").strip()]
    lines += [f"{own_topic_title(key)}: {text.strip()}" for key, text in answers.items() if own_topic_title(key) and text.strip()]
    return remove_contact_details("\n".join(lines))


def fingerprint_of(text: str) -> str:
    """16 characters that change whenever the text changes, used to know when a judgement is out of date."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
