"""Pretends to be a second person standing about 30 m from you who always says yes, so matching
can be tested with one phone. Stop it with Ctrl+C.
Example: python scripts/fake_nearby_user.py --latitude 42.2948 --longitude -83.6990 --server https://...onrender.com"""

import argparse  # reads the command line options
import time  # to wait between sends

import httpx  # makes HTTP requests, like the phone does

NORTH_OFFSET_DEGREES = 0.00027  # about 30 m north of the given point
SEND_EVERY_SECONDS = 15  # same rhythm as the phone app


def read_options() -> argparse.Namespace:
    """Command line options, with defaults that work for a quick test."""
    parser = argparse.ArgumentParser(description="Fake Tangent user who stands next to you and says yes.")
    parser.add_argument("--latitude", type=float, required=True, help="your latitude from the Nearby screen")
    parser.add_argument("--longitude", type=float, required=True, help="your longitude from the Nearby screen")
    parser.add_argument("--server", default="http://localhost:8000", help="backend address")
    parser.add_argument("--email", default="fake.nearby@example.com", help="use a new one to skip the 24 h cooldown")
    parser.add_argument("--first-name", default="Sam")
    parser.add_argument("--tags", default="AI and machine learning,music", help="comma separated interest tags")
    return parser.parse_args()


def log_in_or_sign_up(client: httpx.Client, options: argparse.Namespace) -> dict[str, str]:
    """Log in as the fake user (creating it the first time), set its tags, and return request headers."""
    credentials = {"email": options.email, "password": "fake-user-password"}  # fixed password for the fake user
    login_response = client.post("/login", json=credentials)
    if login_response.status_code != 200:  # first run: the account does not exist yet
        login_response = client.post("/signup", json={**credentials, "first_name": options.first_name})
        login_response.raise_for_status()  # stop with a clear error if signup failed
    headers = {"Authorization": f"Bearer {login_response.json()['token']}"}
    profile = {"first_name": options.first_name, "interest_tags": options.tags.split(",")}
    client.put("/profile", headers=headers, json=profile).raise_for_status()
    return headers


def answer_yes_to_new_matches(client: httpx.Client, headers: dict[str, str], answered_ids: set[int]) -> None:
    """Say yes to every pending match not seen before."""
    for match in client.get("/matches/pending", headers=headers).json()["pending_matches"]:
        if match["id"] in answered_ids:
            continue  # already handled in an earlier round
        answered_ids.add(match["id"])
        print(f"  Matched! {match['distance_bucket']}, {match['number_of_shared_tags']} shared tag(s). Saying yes.")
        answer_response = client.post(f"/matches/{match['id']}/answer", headers=headers, json={"answer": "yes"})
        if answer_response.status_code == 200:  # pending means now waiting for you; connected means you said yes first
            print(f"  Answered yes. Match status: {answer_response.json()['status']}")
        else:  # for example the match expired before the fake user saw it
            print(f"  Could not answer: {answer_response.status_code} {answer_response.text}")


def main() -> None:
    """Log in, then every 15 seconds: send a position next to you and say yes to any new match."""
    options = read_options()
    with httpx.Client(base_url=options.server, timeout=90) as client:  # 90 s covers a sleeping Render server
        headers = log_in_or_sign_up(client, options)
        print(f"Fake user {options.first_name} ({options.email}) with tags: {options.tags}")
        answered_ids: set[int] = set()  # match ids already answered
        while True:  # until Ctrl+C
            position = {"latitude": options.latitude + NORTH_OFFSET_DEGREES, "longitude": options.longitude}
            client.post("/location", headers=headers, json=position).raise_for_status()
            print(f"{time.strftime('%H:%M:%S')} sent position about 30 m north of you")
            answer_yes_to_new_matches(client, headers, answered_ids)
            time.sleep(SEND_EVERY_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped. The fake position disappears from the server within 2 minutes.")
