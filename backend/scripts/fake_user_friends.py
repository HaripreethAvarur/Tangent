"""Used by fake_nearby_user.py: accepts friend requests, and can make the fake user visible in a city for travel mode."""

import httpx  # makes HTTP requests, like the phone does


def accept_friend_requests(client: httpx.Client, headers: dict[str, str]) -> None:
    """Say yes to every friend request waiting for the fake user."""
    for request in client.get("/friends", headers=headers).json()["incoming_requests"]:
        client.post(f"/friends/requests/{request['request_id']}/answer", headers=headers, json={"answer": "accept"})
        print(f"  Accepted a friend request from {request['first_name']}")


def be_visible_in_city(client: httpx.Client, headers: dict[str, str], city_text: str) -> None:
    """Turn on "let visiting friends see I'm here" and report a city like "Ann Arbor|Michigan|United States"."""
    city, region, country = (city_text.split("|") + ["", ""])[:3]  # region and country may be left out
    client.put("/travel/settings", headers=headers, json={"travelling": False, "visible_to_visiting_friends": True})
    client.post("/travel/city", headers=headers, json={"city": city, "region": region, "country": country}).raise_for_status()
    print(f"  Visible to travelling friends in {city}, {region}")
