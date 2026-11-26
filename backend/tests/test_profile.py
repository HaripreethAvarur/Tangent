"""Checks the interest tag list and reading and changing your own profile."""

from signup_helper import sign_up_and_get_headers, test_client  # shared fake phone and signup


def test_interest_tag_list_has_twenty_tags() -> None:
    """The fixed list is served to logged-in users."""
    response = test_client.get("/interest-tags", headers=sign_up_and_get_headers())
    assert response.status_code == 200
    assert len(response.json()["interest_tags"]) == 20  # the list from the spec
    assert "music" in response.json()["interest_tags"]


def test_new_profile_has_no_tags_yet() -> None:
    """Right after signup the profile shows the name and an empty tag list."""
    profile = test_client.get("/profile", headers=sign_up_and_get_headers(first_name="Hari")).json()
    assert profile["first_name"] == "Hari"
    assert profile["interest_tags"] == []  # picked on the next screen


def test_profile_update_saves_tags() -> None:
    """Chosen tags are saved, repeats are dropped and the order is kept."""
    headers = sign_up_and_get_headers()
    update_body = {"first_name": "Sam", "interest_tags": ["music", "chess", "music"]}
    response = test_client.put("/profile", headers=headers, json=update_body)
    assert response.status_code == 200
    assert response.json()["interest_tags"] == ["music", "chess"]  # repeat removed
    assert test_client.get("/profile", headers=headers).json()["first_name"] == "Sam"  # really saved


def test_unknown_tag_is_rejected() -> None:
    """Tags outside the fixed list are refused."""
    update_body = {"first_name": "Sam", "interest_tags": ["music", "skydiving"]}
    response = test_client.put("/profile", headers=sign_up_and_get_headers(), json=update_body)
    assert response.status_code == 400
    assert "skydiving" in response.json()["detail"]  # the message names the bad tag
