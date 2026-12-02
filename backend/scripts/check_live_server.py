"""Runs the whole demo story against a live server with two throwaway users and prints PASS or FAIL per step.
Run it a few minutes before a demo; it also wakes a sleeping Render server. The users stand in the open
ocean so they never match a real person. Example: python scripts/check_live_server.py --server https://...onrender.com"""

import argparse  # reads the command line options
import secrets  # random part of the throwaway emails
import sys  # to return a success or failure code

import httpx  # makes HTTP requests, like the phone does

OCEAN_LATITUDE, OCEAN_LONGITUDE = -20.0, -20.0  # South Atlantic, nobody real is there
THIRTY_METERS_NORTH = 0.00027  # in degrees of latitude


def check(step: str, passed: bool, detail: object = "") -> bool:
    """Print one result line and hand the result back."""
    print(f"{'PASS' if passed else 'FAIL'}  {step}  {detail if not passed else ''}")
    return passed


def new_user(client: httpx.Client, first_name: str, tags: list[str]) -> dict[str, str]:
    """Sign up a throwaway user (deleted later by delete_test_accounts.py) and pick tags."""
    email = f"livecheck_{first_name.lower()}_{secrets.token_hex(3)}@example.com"
    token = client.post("/signup", json={"email": email, "password": "checkpass123", "first_name": first_name}).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    client.put("/profile", headers=headers, json={"first_name": first_name, "interest_tags": tags}).raise_for_status()
    return headers


def main() -> int:
    """Walk through signup, buzz, consent, reveal, chat and cooldown. Returns 0 if every step passed."""
    parser = argparse.ArgumentParser(description="Check a live Tangent server end to end.")
    parser.add_argument("--server", default="http://localhost:8000")
    with httpx.Client(base_url=parser.parse_args().server, timeout=90) as client:  # 90 s covers waking up
        results = [check("server is awake", client.get("/health").json() == {"status": "ok"})]
        hari = new_user(client, "Hari", ["music", "AI and machine learning"])
        sam = new_user(client, "Sam", ["music", "chess"])
        client.post("/location", headers=hari, json={"latitude": OCEAN_LATITUDE, "longitude": OCEAN_LONGITUDE})
        client.post("/location", headers=sam, json={"latitude": OCEAN_LATITUDE + THIRTY_METERS_NORTH, "longitude": OCEAN_LONGITUDE})
        buzz = client.get("/matches/pending", headers=sam).json()["pending_matches"]
        expected_buzz = {"distance_bucket": "within 50 m", "number_of_shared_tags": 1, "matched_by": "interests"}
        results.append(check("buzz within 50 m, nothing identifying", len(buzz) == 1 and buzz[0] == {"id": buzz[0]["id"], **expected_buzz}, buzz))
        if not buzz:
            return 1  # nothing else can be checked without a match
        match_id = buzz[0]["id"]
        statuses = [client.post(f"/matches/{match_id}/answer", headers=person, json={"answer": "yes"}).json().get("status")
                    for person in (hari, sam)]
        results.append(check("yes plus yes connects", statuses == ["pending", "connected"], statuses))
        revealed = client.get("/matches/connected", headers=hari).json()["connected_matches"]
        results.append(check("first name and shared tag revealed", [(match["other_first_name"], match["shared_tags"])
                             for match in revealed[:1]] == [("Sam", ["music"])], revealed[:1]))
        client.post(f"/chat/{match_id}/messages", headers=hari, json={"text": "Hi Sam!"})
        sam_messages = client.get(f"/chat/{match_id}/messages", headers=sam).json()["messages"]
        results.append(check("chat message delivered", [message["text"] for message in sam_messages] == ["Hi Sam!"], sam_messages))
        client.post("/location", headers=hari, json={"latitude": OCEAN_LATITUDE, "longitude": OCEAN_LONGITUDE})
        results.append(check("no second buzz (24 h cooldown)", client.get("/matches/pending", headers=sam).json()["pending_matches"] == []))
    print("ALL PASSED" if all(results) else "SOMETHING FAILED, see the FAIL lines above")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
