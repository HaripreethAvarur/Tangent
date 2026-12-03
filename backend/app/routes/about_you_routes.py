"""GET and PUT /about: "about you" questions people answer in their own words, matched by meaning instead of keywords."""

from fastapi import APIRouter, BackgroundTasks, Depends  # route group, work after the answer, dependencies

from app.about.about_questions import ABOUT_QUESTIONS  # the questions
from app.about.ai_judge import judge_is_configured  # whether an outside AI also reads answers
from app.about.save_answers import read_answers, save_answers, work_out_meaning  # the feature
from app.login.current_user import current_user_id  # refuses requests without a valid token
from app.request_and_response_shapes.about_shapes import AboutAnswers, AboutQuestion, AboutResponse  # shapes
from app.settings import AI_JUDGE_NAME, ANSWER_MAX_CHARACTERS, MAX_OWN_TOPICS  # shown to people

about_you_router = APIRouter()  # holds the routes


def about_of(user_id: int) -> AboutResponse:
    return AboutResponse(answers=read_answers(user_id), questions=[AboutQuestion(**question) for question in ABOUT_QUESTIONS],
                         max_characters=ANSWER_MAX_CHARACTERS, max_own_topics=MAX_OWN_TOPICS,
                         ai_service=AI_JUDGE_NAME if judge_is_configured() else None)


@about_you_router.get("/about")
def get_about(user_id: int = Depends(current_user_id)) -> AboutResponse:
    """The questions, my answers, and who reads them to find matches (so the app can say so honestly)."""
    return about_of(user_id)


@about_you_router.put("/about")
def put_about(body: AboutAnswers, background_tasks: BackgroundTasks, user_id: int = Depends(current_user_id)) -> AboutResponse:
    """Save my answers. Their meaning is worked out right after this answer is sent."""
    save_answers(user_id, body.answers)
    background_tasks.add_task(work_out_meaning, user_id)
    return about_of(user_id)
