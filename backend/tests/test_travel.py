"""Checks travel mode: city level only, opt in on both sides, friends only, and forgetting cities."""

from datetime import datetime, timedelta, timezone  # to make a city report old

from sqlalchemy import update  # to age a city report

from app.cleanup.regular_cleanup import run_cleanup_once  # the background tidy-up
from app.database.connection import database_engine  # the test database
from app.database.tables.city_presence_table import city_presences_table  # stored cities
from signup_helper import answer, matched_pair, test_client

CHICAGO = {"city": "Chicago", "region": "Illinois", "country": "United States"}


def make_friends(latitude: float) -> tuple[dict, dict]:
    """Two users who connected and then became friends."""
    hari, sam, match_id = matched_pair(latitude)
    answer(hari, match_id, "yes")
    answer(sam, match_id, "yes")
    for person in (hari, sam):  # each asks, the second ask means yes
        test_client.post("/friends/requests", headers=person, json={"connection_id": match_id})
    return hari, sam


def settings(headers: dict[str, str], travelling: bool, visible: bool) -> None:
    test_client.put("/travel/settings", headers=headers, json={"travelling": travelling, "visible_to_visiting_friends": visible})


def report(headers: dict[str, str], city: dict) -> dict:
    return test_client.post("/travel/city", headers=headers, json=city).json()


def test_travelling_friend_sees_visible_friend_in_the_same_city() -> None:
    hari, sam = make_friends(-30.0)
    settings(sam, travelling=False, visible=True)  # Sam lives in Chicago and lets visiting friends see him
    report(sam, {"city": "chicago ", "region": "illinois", "country": "united states"})  # spelling differences do not matter
    settings(hari, travelling=True, visible=False)
    found = report(hari, CHICAGO)
    assert found["city_label"] == "Chicago, Illinois"
    assert [friend["first_name"] for friend in found["friends"]] == ["Sam"]
    assert report(hari, {"city": "Detroit", "region": "Michigan", "country": "United States"})["friends"] == []


def test_nothing_without_opting_in_or_being_friends() -> None:
    hari, sam = make_friends(-31.0)
    assert test_client.post("/travel/city", headers=hari, json=CHICAGO).status_code == 403  # switches off: city refused
    settings(sam, travelling=True, visible=False)  # Sam is in Chicago but did not choose to be visible
    report(sam, CHICAGO)
    settings(hari, travelling=True, visible=False)
    assert report(hari, CHICAGO)["friends"] == []
    settings(sam, travelling=False, visible=True)  # now visible, but Hari stops travelling
    report(sam, CHICAGO)
    settings(hari, travelling=False, visible=True)
    assert test_client.get("/travel/friends-here", headers=hari).json()["friends"] == []  # only travellers are told


def test_turning_off_and_time_forget_the_city() -> None:
    hari, sam = make_friends(-32.0)
    settings(sam, travelling=False, visible=True)
    report(sam, CHICAGO)
    settings(hari, travelling=True, visible=False)
    assert len(report(hari, CHICAGO)["friends"]) == 1
    settings(sam, travelling=False, visible=False)  # Sam turns everything off: his city is deleted at once
    assert test_client.get("/travel/friends-here", headers=hari).json()["friends"] == []
    thirteen_hours_ago = datetime.now(timezone.utc) - timedelta(hours=13)
    with database_engine.begin() as connection:  # Hari's own report goes stale
        connection.execute(update(city_presences_table).values(updated_at=thirteen_hours_ago))
    assert run_cleanup_once()[3] >= 1  # old cities are deleted by the background tidy-up
    assert test_client.get("/travel/friends-here", headers=hari).json() == {"city_label": None, "friends": []}
