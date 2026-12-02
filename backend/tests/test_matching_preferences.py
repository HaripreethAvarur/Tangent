"""Checks matching preferences: quiet hours (in the person's own time zone) and both people's chosen distance."""

from datetime import UTC, datetime  # fixed times for the quiet hours rule

from app.preferences.matching_preferences import DEFAULT_PREFERENCES, is_quiet_now  # the rule under test
from signup_helper import pending_matches, send_location, sign_up_with_tags, test_client


def preferences(radius: float = 200, quiet: bool = False, start: int = 0, end: int = 0, offset: int = 0) -> dict:
    return {"radius_meters": radius, "quiet_hours_enabled": quiet, "quiet_start_minute": start, "quiet_end_minute": end, "utc_offset_minutes": offset}


def test_quiet_hours_work_across_midnight_and_time_zones() -> None:
    night = preferences(quiet=True, start=22 * 60, end=8 * 60, offset=-5 * 60)  # 22:00 to 08:00 in Michigan (UTC-5)
    assert is_quiet_now(night, datetime(2026, 12, 1, 4, 0, tzinfo=UTC))  # 23:00 in Michigan
    assert is_quiet_now(night, datetime(2026, 12, 1, 12, 0, tzinfo=UTC))  # 07:00 in Michigan
    assert not is_quiet_now(night, datetime(2026, 12, 1, 18, 0, tzinfo=UTC))  # 13:00 in Michigan
    assert not is_quiet_now(DEFAULT_PREFERENCES)  # off by default


def test_nobody_is_buzzed_during_quiet_hours() -> None:
    sleepy, awake = sign_up_with_tags("Sleepy", ["reading"]), sign_up_with_tags("Awake", ["reading"])
    now_minute = datetime.now(UTC).hour * 60 + datetime.now(UTC).minute
    quiet_now = preferences(quiet=True, start=(now_minute - 30) % 1440, end=(now_minute + 30) % 1440)  # quiet right now
    assert test_client.put("/preferences", headers=sleepy, json=quiet_now).json()["quiet_hours_enabled"] is True
    send_location(sleepy, -70.0, -70.0)
    send_location(awake, -70.0001, -70.0)
    assert pending_matches(awake) == [] and pending_matches(sleepy) == []


def test_both_people_must_allow_the_distance() -> None:
    wide, campus = sign_up_with_tags("Wide", ["cooking"]), sign_up_with_tags("Campus", ["cooking"])
    test_client.put("/preferences", headers=wide, json=preferences(radius=1000))
    send_location(campus, -71.0, -71.0)
    send_location(wide, -71.0081, -71.0)  # about 900 m away: inside Wide's 1 km, outside Campus's 200 m
    assert pending_matches(wide) == []
    test_client.put("/preferences", headers=campus, json=preferences(radius=1000))  # now both chose 1 km
    send_location(wide, -71.0081, -71.0)
    assert [match["distance_bucket"] for match in pending_matches(wide)] == ["within 1 km"]


def test_only_the_offered_distances_are_accepted() -> None:
    headers = sign_up_with_tags("Greedy", ["art"])
    assert test_client.put("/preferences", headers=headers, json=preferences(radius=50_000)).status_code == 422
    assert test_client.get("/preferences", headers=headers).json()["radius_meters"] == 200  # unchanged default
