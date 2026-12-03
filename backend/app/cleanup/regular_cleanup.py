"""Tidies the database every 30 seconds while the server runs, even when no phone is sending anything.
Without this, the last positions would stay stored after everyone closes the app."""

import asyncio  # lets the tidy-up loop run next to the web server
from collections.abc import AsyncIterator  # type of the lifespan function below
from contextlib import asynccontextmanager  # FastAPI's standard way to run code at start and stop

from fastapi import FastAPI  # the app type

from app.consent.expire_old_matches import expire_old_matches  # pending matches older than 120 s
from app.demo.run_demo import demo_forever  # demo people for alpha testing
from app.events.forget_ended_events import forget_ended_event_memberships  # events that are over
from app.locations.delete_old_locations import delete_old_locations  # positions older than 120 s
from app.safety.rate_limit import forget_quiet_keys  # rate limit memory
from app.settings import CLEANUP_EVERY_SECONDS, DEMO_PEOPLE_ENABLED  # 30 seconds, and whether demo people run
from app.travel.forget_old_cities import forget_old_cities  # cities older than 12 hours


def run_cleanup_once() -> tuple[int, int, int, int]:
    """Delete old positions, expire old matches, end finished events, forget old cities. Returns how many of each."""
    forget_quiet_keys()  # also trim the rate limit memory
    return delete_old_locations(), expire_old_matches(), forget_ended_event_memberships(), forget_old_cities()


async def cleanup_forever() -> None:
    """Run the cleanup, wait, repeat, until the server stops."""
    while True:
        try:
            await asyncio.to_thread(run_cleanup_once)  # database work in a thread so requests are not blocked
        except Exception as problem:  # a database hiccup must never stop the loop
            print(f"Cleanup failed, will retry: {problem}")
        await asyncio.sleep(CLEANUP_EVERY_SECONDS)


@asynccontextmanager
async def run_cleanup_in_background(app: FastAPI) -> AsyncIterator[None]:
    """Start the cleanup loop (and the demo people, when switched on) with the server, and stop them with it."""
    tasks = [asyncio.create_task(cleanup_forever())]  # starts running alongside the server
    if DEMO_PEOPLE_ENABLED:
        tasks.append(asyncio.create_task(demo_forever()))
    yield  # the server handles requests while we wait here
    for task in tasks:
        task.cancel()  # server is stopping
    # v4: Redis keys that expire on their own replace this loop.
