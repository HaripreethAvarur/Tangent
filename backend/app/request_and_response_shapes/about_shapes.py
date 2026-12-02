"""Shapes of the data for GET and PUT /about."""

from pydantic import BaseModel, Field, field_validator  # Pydantic checks JSON against these shapes

from app.about.about_questions import QUESTION_KEYS  # the questions that exist
from app.settings import ANSWER_MAX_CHARACTERS  # 1500


class AboutQuestion(BaseModel):
    key: str
    question: str
    hint: str


class AboutAnswers(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)  # {question key: what I wrote}

    @field_validator("answers")
    @classmethod
    def known_and_not_too_long(cls, answers: dict[str, str]) -> dict[str, str]:
        """Only known questions, each answer at most ANSWER_MAX_CHARACTERS."""
        unknown = set(answers) - QUESTION_KEYS
        if unknown:
            raise ValueError(f"unknown questions: {', '.join(sorted(unknown))}")
        if any(len(text) > ANSWER_MAX_CHARACTERS for text in answers.values()):
            raise ValueError(f"each answer can be at most {ANSWER_MAX_CHARACTERS} characters")
        return answers


class AboutResponse(AboutAnswers):
    questions: list[AboutQuestion]  # in the order the app shows them
    max_characters: int  # per answer
    ai_service: str | None  # who else reads the answers to match people, or None when only this server does
