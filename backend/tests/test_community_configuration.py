"""Checks that a community can bring its own interest tags without changing code."""

import pytest  # tmp_path gives a throwaway folder

from app.interests.interest_tag_list import BUILT_IN_TAGS, load_interest_tags  # the loader under test
from signup_helper import test_client


def test_built_in_tags_are_used_by_default() -> None:
    assert load_interest_tags(None) == BUILT_IN_TAGS and len(BUILT_IN_TAGS) == 20


def test_a_community_tags_file_is_read(tmp_path) -> None:
    tags_file = tmp_path / "conference_tags.txt"
    tags_file.write_text("# tags for a robotics conference\nComputer vision\n\nMotion planning\nHardware\n")
    assert load_interest_tags(str(tags_file)) == ["Computer vision", "Motion planning", "Hardware"]


def test_a_broken_tags_file_fails_loudly(tmp_path) -> None:
    tags_file = tmp_path / "bad.txt"
    tags_file.write_text("music, chess\n")  # commas would break how tags are stored
    with pytest.raises(ValueError):
        load_interest_tags(str(tags_file))


def test_source_endpoint_reports_the_running_version() -> None:
    assert "version" in test_client.get("/v1/source").json()
