"""What demo people do every few seconds: stand at their place, say yes to every buzz, accept friend requests.
Event personas take turns being online (about a third at a time), so buzzes arrive one after another, like a real event."""

from datetime import UTC, datetime  # which turn it is

from sqlalchemy import and_, or_, select  # query building blocks

from app.consent.answer_match import answer_match  # the same yes as a phone sends
from app.database.connection import database_engine  # the shared database engine
from app.database.tables.friendship_table import friendships_table  # friend requests
from app.database.tables.match_table import matches_table  # buzzes
from app.demo.personas import PERSONAS, is_event_persona, persona_position  # the personalities
from app.friends.answer_friend_request import answer_friend_request  # the same accept as a phone sends
from app.friends.friendship_lookup import REQUESTED  # a request waiting for an answer
from app.locations.save_latest_location import save_latest_location  # the same position update as a phone sends
from tangent_core.match_status import PENDING, WAITING  # a buzz nobody answered yet

TURN_MINUTES = 4  # event personas change turns this often
TURNS = 3  # so about a third of them are online at any moment


def is_online_now(index: int, now: datetime) -> bool:
    """Campus personas are always there; event personas only on their turn."""
    return (index + (now.hour * 60 + now.minute) // TURN_MINUTES) % TURNS == 0


def refresh_positions(user_ids: dict[str, int]) -> None:
    now = datetime.now(UTC)
    for index, persona in enumerate(PERSONAS):
        if not is_event_persona(persona) or is_online_now(index, now):
            save_latest_location(user_ids[persona["key"]], *persona_position(persona, index))


def answer_buzzes_and_friend_requests(user_ids: dict[str, int]) -> None:
    """Yes to every buzz and every friend request waiting for a demo person."""
    demo_ids = list(user_ids.values())
    match = matches_table.c
    waiting_for_demo = or_(and_(match.first_user_id.in_(demo_ids), match.first_user_answer == WAITING),
                           and_(match.second_user_id.in_(demo_ids), match.second_user_answer == WAITING))
    with database_engine.connect() as connection:
        buzzes = connection.execute(select(matches_table).where(match.status == PENDING, waiting_for_demo)).all()
        requests = connection.execute(select(friendships_table).where(
            friendships_table.c.receiver_user_id.in_(demo_ids), friendships_table.c.status == REQUESTED)).all()
    for buzz in buzzes:
        demo_id = buzz.first_user_id if buzz.first_user_id in demo_ids and buzz.first_user_answer == WAITING else buzz.second_user_id
        try:
            answer_match(demo_id, buzz.id, "yes")
        except (LookupError, ValueError):
            pass  # expired or answered meanwhile
    for request in requests:
        try:
            answer_friend_request(request.receiver_user_id, request.id, accept=True)
        except LookupError:
            pass  # answered or withdrawn meanwhile
