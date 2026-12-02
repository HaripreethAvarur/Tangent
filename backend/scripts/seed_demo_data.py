"""Fills a fresh server with demo people, so a newcomer sees a working app in minutes without two phones.
Creates Ava, Ben, Chen and Dana (password "demo-password"), connects Ava and Ben with a chat, makes them friends,
and creates a demo event. Uses only the public API, so it works against a local or a hosted server.
Example: python scripts/seed_demo_data.py --server http://localhost:8000"""

import argparse  # reads the command line options

import httpx  # makes HTTP requests, like the phone does

DEMO_PASSWORD = "demo-password"
DEMO_PEOPLE = {"Ava": ["music", "AI and machine learning", "coffee"], "Ben": ["music", "chess"],
               "Chen": ["hiking", "photography"], "Dana": ["startups", "open source"]}
DEMO_ABOUT = {"Ava": "I build small robots and love jazz piano.", "Ben": "Chess openings and vinyl records keep me up at night.",
              "Chen": "Landscape photography on long hikes.", "Dana": "Running an open source startup for climate data."}


def log_in_or_sign_up(client: httpx.Client, first_name: str, tags: list[str]) -> dict[str, str]:
    """A demo account (created the first time), with its interests set. Returns request headers."""
    credentials = {"email": f"{first_name.lower()}.demo@example.com", "password": DEMO_PASSWORD}
    answer = client.post("/v1/login", json=credentials)
    if answer.status_code != 200:
        answer = client.post("/v1/signup", json={**credentials, "first_name": first_name})
        answer.raise_for_status()
    headers = {"Authorization": f"Bearer {answer.json()['token']}"}
    client.put("/v1/profile", headers=headers, json={"first_name": first_name, "interest_tags": tags}).raise_for_status()
    client.put("/v1/about", headers=headers, json={"answers": {"about_me": DEMO_ABOUT[first_name]}})  # matched by meaning too
    return headers


def main() -> None:
    """Create the people, connect Ava and Ben with a short chat, befriend them, and create an event."""
    parser = argparse.ArgumentParser(description="Fill a Tangent server with demo data.")
    parser.add_argument("--server", default="http://localhost:8000")
    with httpx.Client(base_url=parser.parse_args().server, timeout=90) as client:
        people = {name: log_in_or_sign_up(client, name, tags) for name, tags in DEMO_PEOPLE.items()}
        for name, latitude in (("Ava", -15.0), ("Ben", -15.0002)):  # 22 m apart in the open ocean, so no real person matches
            client.post("/v1/location", headers=people[name], json={"latitude": latitude, "longitude": -15.0})
        for match in client.get("/v1/matches/pending", headers=people["Ava"]).json()["pending_matches"]:
            for name in ("Ava", "Ben"):
                client.post(f"/v1/matches/{match['id']}/answer", headers=people[name], json={"answer": "yes"})
            client.post(f"/v1/chat/{match['id']}/messages", headers=people["Ava"], json={"text": "Hi Ben! Coffee at the library?"})
            client.post(f"/v1/chat/{match['id']}/messages", headers=people["Ben"], json={"text": "Sure, see you in 10 minutes"})
            for name in ("Ava", "Ben"):  # each asks, so they become friends
                client.post("/v1/friends/requests", headers=people[name], json={"connection_id": match["id"]})
        event = client.post("/v1/events", headers=people["Dana"], json={"name": "Tangent Demo Day", "duration_days": 7}).json()
        print(f"Demo people: {', '.join(f'{name.lower()}.demo@example.com' for name in DEMO_PEOPLE)} (password {DEMO_PASSWORD})")
        print(f"Ava and Ben are connected, have a chat and are friends. Join the demo event with code {event['join_code']}.")


if __name__ == "__main__":
    main()
