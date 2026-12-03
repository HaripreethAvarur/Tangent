"""Runs the demo people every few seconds while the server runs, when DEMO_PEOPLE_ENABLED is true."""

import asyncio  # runs next to the web server

from app.demo.create_demo_people import ensure_demo_people  # accounts
from app.demo.demo_actions import answer_buzzes_and_friend_requests, refresh_positions  # presence and yes
from app.demo.demo_chat import reply_in_chats  # messages
from app.demo.demo_event import ensure_demo_event  # the online event
from app.settings import DEMO_EVERY_SECONDS  # 10 seconds


def run_demo_once() -> None:
    """One round: make sure everyone exists, stand in place, answer, chat."""
    user_ids = ensure_demo_people()
    ensure_demo_event(user_ids)
    refresh_positions(user_ids)
    answer_buzzes_and_friend_requests(user_ids)
    reply_in_chats(user_ids)


async def demo_forever() -> None:
    """Repeat run_demo_once until the server stops; a failed round is retried next time."""
    while True:
        try:
            await asyncio.to_thread(run_demo_once)  # database work in a thread so requests are not blocked
        except Exception as problem:  # never let a demo problem stop the loop or the server
            print(f"Demo round failed, will retry: {problem}")
        await asyncio.sleep(DEMO_EVERY_SECONDS)
