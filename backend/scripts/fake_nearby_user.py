"""Pretends to be a second person standing about 30 m from you who always says yes, so matching
can be tested with one phone. It also replies in chat and accepts friend requests.
Each run is a brand-new fake person unless --email is given. Stop it with Ctrl+C.
Example: python scripts/fake_nearby_user.py --latitude 42.2948 --longitude -83.6990 --server https://...onrender.com"""

import argparse  # reads the command line options
import time  # clock time for the log lines

import httpx  # makes HTTP requests, like the phone does

from fake_user_account import log_in_or_sign_up, new_fake_email  # account setup, in the same folder
from fake_chat_replies import wait_and_reply  # answers chat every 3 seconds while waiting, in the same folder
from fake_user_friends import accept_friend_requests, be_visible_in_city  # friends and travel

NORTH_OFFSET_DEGREES = 0.00027  # about 30 m north of the given point
SEND_EVERY_SECONDS = 15  # same rhythm as the phone app
NO_MATCH_HINT = ("  No match yet. Check: the app is open on the Nearby screen with a recent 'Last sent', you are\n"
                 "  within 200 m of the given coordinates, and you share at least one interest with the fake user.")


def read_options() -> argparse.Namespace:
    """Command line options, with defaults that work for a quick test."""
    parser = argparse.ArgumentParser(description="Fake Tangent user who stands next to you and says yes.")
    parser.add_argument("--latitude", type=float, required=True, help="your latitude from the Nearby screen")
    parser.add_argument("--longitude", type=float, required=True, help="your longitude from the Nearby screen")
    parser.add_argument("--server", default="http://localhost:8000", help="backend address")
    parser.add_argument("--email", default=None, help="reuse a fake person; default is a new one every run")
    parser.add_argument("--first-name", default="Sam")
    parser.add_argument("--tags", default="AI and machine learning,music", help="comma separated interest tags")
    parser.add_argument("--city", default=None, help='be visible to travelling friends, e.g. "Ann Arbor|Michigan|United States"')
    return parser.parse_args()


def answer_yes_to_new_matches(client: httpx.Client, headers: dict[str, str], answered_ids: set[int]) -> None:
    """Say yes to every pending match not seen before."""
    for match in client.get("/matches/pending", headers=headers).json()["pending_matches"]:
        if match["id"] in answered_ids:
            continue  # already handled in an earlier round
        answered_ids.add(match["id"])
        print(f"  Matched! {match['distance_bucket']}, {match['number_of_shared_tags']} shared tag(s). Saying yes.")
        answer_response = client.post(f"/matches/{match['id']}/answer", headers=headers, json={"answer": "yes"})
        print(f"  Answer result: {answer_response.status_code} {answer_response.text}")  # pending means waiting for you


def main() -> None:
    """Log in, then every 15 seconds: send a position next to you and say yes to any new match."""
    options = read_options()
    email = options.email or new_fake_email()  # a new person each run avoids the 24 hour cooldown
    with httpx.Client(base_url=options.server, timeout=90) as client:  # 90 s covers a sleeping Render server
        headers = log_in_or_sign_up(client, email, options.first_name, options.tags.split(","))
        print(f"Fake user {options.first_name} ({email}) with tags: {options.tags}")
        if options.city:
            be_visible_in_city(client, headers, options.city)  # for testing travel mode
        answered_ids: set[int] = set()  # match ids already answered
        newest_seen_ids: dict[int, int] = {}  # per chat, the newest message id already read
        for round_number in range(1, 10_000):  # practically forever, until Ctrl+C
            position = {"latitude": options.latitude + NORTH_OFFSET_DEGREES, "longitude": options.longitude}
            client.post("/location", headers=headers, json=position).raise_for_status()
            print(f"{time.strftime('%H:%M:%S')} sent position about 30 m north of you")
            answer_yes_to_new_matches(client, headers, answered_ids)
            accept_friend_requests(client, headers)  # so friends and travel can be tested alone
            if round_number == 2 and not answered_ids:  # 30 seconds and still nothing
                print(NO_MATCH_HINT)
            wait_and_reply(client, headers, newest_seen_ids, SEND_EVERY_SECONDS)  # chat back while waiting


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped. The fake position disappears from the server within 2 minutes.")
