"""Shapes of the data for GET and PUT /about."""

from pydantic import BaseModel, Field, field_validator  # Pydantic checks JSON against these shapes

from app.about.about_questions import QUESTION_KEYS, own_topic_title  # the questions that exist, and own topics
from app.settings import ANSWER_MAX_CHARACTERS, MAX_OWN_TOPICS, OWN_TOPIC_TITLE_MAX_CHARACTERS  # limits


class AboutQuestion(BaseModel):
    key: str
    question: str
    hint: str


class AboutAnswers(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)  # {question key or "topic:<my title>": what I wrote}

    @field_validator("answers")
    @classmethod
    def known_and_not_too_long(cls, answers: dict[str, str]) -> dict[str, str]:
        """Only known questions or my own topics (at most MAX_OWN_TOPICS, short titles), each answer at most ANSWER_MAX_CHARACTERS."""
        own_titles = [own_topic_title(key) for key in answers if own_topic_title(key) is not None]
        unknown = set(answers) - QUESTION_KEYS - {key for key in answers if own_topic_title(key) is not None}
        if unknown:
            raise ValueError(f"unknown questions: {', '.join(sorted(unknown))}")
        if len(own_titles) > MAX_OWN_TOPICS or any(not 1 <= len(title) <= OWN_TOPIC_TITLE_MAX_CHARACTERS for title in own_titles):
            raise ValueError(f"at most {MAX_OWN_TOPICS} own topics, each with a title of 1 to {OWN_TOPIC_TITLE_MAX_CHARACTERS} characters")
        if any(len(text) > ANSWER_MAX_CHARACTERS for text in answers.values()):
            raise ValueError(f"each answer can be at most {ANSWER_MAX_CHARACTERS} characters")
        return answers


class AboutResponse(AboutAnswers):
    questions: list[AboutQuestion]  # in the order the app shows them
    max_characters: int  # per answer
    max_own_topics: int  # how many topics people may add themselves
    ai_service: str | None  # who else reads the answers to match people, or None when only this server does
