# Tangent

Tangent is an open-source app that nudges two nearby people who share interests to say hi.

When someone with shared interests is physically near you, both phones buzz with one question: "Someone near you shares your interests, want to say hi?". Names are revealed only if both people tap yes, and then they can chat. Nobody ever sees anyone's location, only a rough distance like "within 100 m".

It is a nudge to talk to a stranger on campus, not a dating app.

## What works today

- **Accounts:** sign up with email, password and first name, log in, and stay logged in after closing the app. Passwords are stored only as salted PBKDF2 hashes, and the phone keeps its login token in encrypted storage.
- **Interests:** pick interest tags from a fixed list of 20 (music, chess, hiking, AI and machine learning, and so on), and edit them any time.
- **Location:** while the app is open, the phone sends its GPS position every 15 seconds as the logged-in user. The server keeps only the latest position per user, and a background tidy-up deletes any position older than 2 minutes every 30 seconds, even when no phone is sending.
- **Matching and the buzz:** when two people with the app open are within 200 m and share at least one interest (Jaccard similarity at least 0.1), the server creates a match. Both phones check every 5 seconds, vibrate, and ask "Someone within 50 m shares 1 of your interests. Want to say hi?". Nothing identifying is shown, only a rough distance and how many interests are shared. The same two people are matched at most once every 24 hours.
- **Mutual consent and reveal:** Yes and No go to the server. Only if both say yes within 2 minutes does the match become connected, and then each person sees the other's first name and shared interests ("You matched with Sam! You both like music."). Any no, or no answer in time, reveals nothing.
- **Chat:** connected people can message each other (up to 500 characters). Only those two people can read or write; the phone checks for new messages every 3 seconds and downloads only what is new.
- A **FastAPI backend** with these endpoints. Everything except health, signup and login needs `Authorization: Bearer <token>`.

  | Endpoint | What it does |
  |---|---|
  | `GET /health` | `{"status": "ok"}` |
  | `POST /signup` | email, password, first_name; returns a token |
  | `POST /login` | email, password; returns a token |
  | `GET /interest-tags` | the fixed tag list |
  | `GET /profile`, `PUT /profile` | read or change your own first name and tags |
  | `POST /location` | latitude, longitude; saves your latest position and runs matching |
  | `GET /matches/pending` | your pending matches: id, distance bucket, number of shared tags only |
  | `POST /matches/{id}/answer` | `yes` or `no`; returns the match status |
  | `GET /matches/connected` | your connections: id, the other person's first name, shared tags |
  | `GET /chat/{match_id}/messages?after_id=0` | chat messages newer than `after_id` |
  | `POST /chat/{match_id}/messages` | send a message (1 to 500 characters) |

- A **database layer** that runs on a local SQLite file or on hosted PostgreSQL, chosen by one environment variable. Tables: `users`, `login_tokens`, `latest_locations`, `matches`, `chat_messages`.
- A **phone app** (React Native with Expo) with Signup, Login, Interest Picker, Nearby, My connections and Chat screens. Nearby greets you by name, lists your interests, and shows your coordinates, the last successful send time, and any error in red.
- The backend is **hosted on Render** with a managed PostgreSQL database, and redeploys on every push to `main`.
- The phone app is **published through Expo (EAS Update)** and opened in the Expo Go app, so no laptop needs to be on the same Wi-Fi as the phone.

Every version 1 feature is in place. What is left before the demo, and later versions, are listed at the end of the development log (see [docs/DEVELOPMENT_LOG.md](docs/DEVELOPMENT_LOG.md) and [docs/ROADMAP.md](docs/ROADMAP.md)).

## How it fits together

```mermaid
flowchart LR
    Phone["Phone<br/>Expo Go app<br/>(token in secure storage)"] -- "signup, login, profile<br/>POST /location every 15 s" --> Backend["FastAPI backend<br/>(Render)"]
    Backend -- "users, login tokens,<br/>latest position per user" --> Database[("PostgreSQL<br/>(Render)")]
    Developer["Developer"] -- "git push" --> GitHub["GitHub repo"]
    GitHub -- "auto deploy" --> Backend
    Developer -- "eas update" --> Expo["Expo update servers"]
    Expo -- "app code" --> Phone
```

## Repository layout

```
backend/
  main.py                    starts the server (python main.py)
  requirements.txt           Python packages
  app/
    server.py                builds the FastAPI app, creates tables, plugs in routes
    settings.py              reads PORT and DATABASE_URL in one place
    database/                engine, table definitions, table creation
    login/                   password hashing, login tokens, current user check
    accounts/                creating accounts and checking logins
    profile/                 reading and changing your own profile
    interests/               the fixed interest tag list
    locations/               saving a user's latest position, deleting old ones
    proximity/               haversine distance, distance labels, nearby users
    matching/                Jaccard similarity, 24 hour pair cooldown, creating and reading matches
    consent/                 match states, answering yes or no, expiry, revealing connections
    chat/                    who may chat, sending and reading messages
    cleanup/                 background tidy-up every 30 s (old positions, old matches)
    routes/                  thin HTTP routes (health, signup and login, profile, location)
    request_and_response_shapes/   Pydantic models for request and response bodies
  tests/                     pytest tests (use a throwaway SQLite file)
  scripts/show_latest_locations.py   prints the latest_locations table
  scripts/fake_nearby_user.py        a fake person beside you who says yes and replies in chat, for testing with one phone
  scripts/check_live_server.py       runs the whole demo story against a server and prints PASS or FAIL per step
  scripts/delete_test_accounts.py    removes @example.com test accounts and their data (lists first, --yes deletes)
frontend/
  App.tsx                    decides which screen to show
  src/screens/               Starting, Signup, Login, Interest Picker, Nearby, Connected list, Chat
  src/components/            InterestTagButton, BuzzPrompt (Yes / No), RevealPrompt ("You matched"), ChatBubble
  src/saved_login/           keeps the login token in encrypted storage
  src/settings/              server address
  src/server_calls/          one shared request helper plus one file per backend area
  src/repeating_tasks/       location every 15 s, matches and connections every 5 s, chat messages every 3 s
render.yaml                  Render Blueprint (web service plus PostgreSQL)
docs/                        spec, roadmap, deployment guide, development log
```

## Requirements

- Python 3.11 or newer
- Node.js 20 or newer
- The **Expo Go** app on your phone
- For hosting: free accounts on [Render](https://render.com) and [Expo](https://expo.dev)

On the University of Michigan Great Lakes cluster, load the tools first:

```bash
module load python/3.11.5 node.js/22.14.0
```

## Run the backend and tests

```bash
cd backend
python3 -m venv ../.venv
source ../.venv/bin/activate          # Windows: ..\.venv\Scripts\activate
pip install -r requirements.txt
pytest                                # all tests must pass
python main.py                        # serves on http://0.0.0.0:8000
```

Check it: open `http://localhost:8000/health`, which should show `{"status":"ok"}`. Interactive API docs are at `http://localhost:8000/docs`.

Environment variables (see `backend/.env.example`):

| Name | Default | Meaning |
|---|---|---|
| `PORT` | `8000` | Port the server listens on. Render sets this itself. |
| `DATABASE_URL` | `sqlite:///./tangent.db` | Database address. `postgres://` addresses are rewritten automatically to the form SQLAlchemy needs. |

## Run the phone app

There are two ways. Both need the backend address in `EXPO_PUBLIC_API_URL`.

### Option 1: laptop and phone on the same Wi-Fi

```bash
cd frontend
npm install
echo "EXPO_PUBLIC_API_URL=http://<laptop-ip>:8000" > .env
npx expo start
```

Find the laptop IP with `ipconfig getifaddr en0` (Mac) or `ipconfig` (Windows). Scan the QR code with Expo Go (Android) or the Camera app (iPhone). `cd backend && python main.py --with-app` starts the backend and the Expo dev server together.

Campus Wi-Fi often blocks phone to laptop traffic. If the phone cannot open `http://<laptop-ip>:8000/health`, use a phone hotspot or Option 2.

### Option 2: hosted backend and published app (works from anywhere)

This is how the project is currently tested, because it works from a remote machine such as Great Lakes.

1. **Backend:** deploy once with the Render Blueprint, following [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). After that, every `git push` to `main` redeploys.
2. **Server address for the app:** store it once as an Expo environment variable:
   ```bash
   cd frontend
   npx eas-cli@latest login --device        # device code login, works on remote machines
   npx eas-cli@latest env:create --name EXPO_PUBLIC_API_URL --value https://<your-service>.onrender.com \
       --environment development --environment preview --environment production --visibility plaintext
   ```
3. **Publish the app** after each change:
   ```bash
   npx eas-cli@latest update --branch main --environment development --message "what changed"
   ```
4. **Open it on the phone:** sign in to Expo Go with the same Expo account, open the update on expo.dev, click **Preview** and scan the QR code. Afterwards, fully closing and reopening the app loads the newest update.

## Test with one phone

`backend/scripts/fake_nearby_user.py` pretends to be a second person about 30 m from you who always says yes and replies in chat. Every run is a brand-new fake person, so the 24 hour cooldown never gets in the way.

1. Open the app on your phone, stay on the Nearby screen, and note the latitude and longitude it shows.
2. Run, with your numbers:
   ```bash
   cd backend
   ../.venv/bin/python scripts/fake_nearby_user.py --latitude 42.2948 --longitude -83.6990 \
       --server https://<your-service>.onrender.com
   ```
   The fake user "Sam" has the tags AI and machine learning and music (change them with `--tags "music,chess"`). You need at least one tag in common.
3. Within about 20 seconds the script prints `Matched!` and the phone vibrates and shows the buzz popup. If haptics are off on the iPhone (Settings, Sounds and Haptics), only the popup appears.
4. Tap **Yes**. The fake user has already said yes, so within about 5 seconds the phone shows "You matched with Sam!".
5. Tap **Say hi in chat** and send a message. The fake user's reply arrives within about 15 seconds.
6. Stop it with Ctrl+C. Run it again for a new fake person. Use `--email` only to reuse the same fake person (then the 24 hour cooldown applies).

If the script says `Matched!` but the phone shows nothing, the phone is probably still on an older app version: fully close Expo Go and open the newest update through **Preview** on expo.dev.

## Check a live server

```bash
cd backend
../.venv/bin/python scripts/check_live_server.py --server https://<your-service>.onrender.com
```

Signs up two throwaway users in the open ocean and walks through buzz, consent, reveal, chat and cooldown, printing PASS or FAIL for each. It also wakes a sleeping free Render server, so it is a good thing to run before a demo.

## Look inside the database

`backend/scripts/show_latest_locations.py` prints every row of the `latest_locations` table using `DATABASE_URL`:

```bash
cd backend
../.venv/bin/python scripts/show_latest_locations.py        # local SQLite
```

For the hosted database, copy the **External Database URL** from the Render database page and enter it without echoing it (it contains the password). The Great Lakes cluster blocks outgoing database connections (port 5432), so run this on a personal computer:

```bash
pip install "psycopg[binary]"
read -s "DATABASE_URL?DB URL: " && export DATABASE_URL && echo     # zsh (Mac)
# bash: read -s -p "DB URL: " DATABASE_URL && export DATABASE_URL && echo
python -c 'import os, psycopg; rows = psycopg.connect(os.environ["DATABASE_URL"]).execute("select * from latest_locations").fetchall(); [print(r) for r in rows]; print(len(rows), "rows")'
```

Each row is `(user_id, latitude, longitude, updated_at)`.

To see accounts, logins and locations together:

```bash
python - <<'PYTHON'
import os, psycopg
db = psycopg.connect(os.environ["DATABASE_URL"])
print("USERS (id, email, first name, interests, created)")
for row in db.execute("select id, email, first_name, interest_tags, created_at from users order by id"):
    print("  ", row)
print("\nLOGINS (user id, number of logins)")
for row in db.execute("select user_id, count(*) from login_tokens group by user_id order by user_id"):
    print("  ", row)
print("\nLATEST LOCATIONS (user id, latitude, longitude, updated)")
for row in db.execute("select user_id, latitude, longitude, updated_at from latest_locations order by updated_at desc"):
    print("  ", row)
PYTHON
```

Password hashes are deliberately left out; they are not readable anyway.

## Contributing

- `main` must always run. Build each feature on its own branch (for example `feature/blocking`) and merge it when its tests pass.
- Keep files small (about 30 to 40 lines, never above 60), one job per file, descriptive names, type hints, and a comment on every meaningful line.
- Run `cd backend && pytest` and `cd frontend && npx tsc --noEmit` before every commit.
- Never commit secrets. `.env` files are ignored by git.
- Example: chat was built on `feature/chat`, tested, then merged into `main` with `git merge --no-ff feature/chat`.

## Documents

- [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md): running the live demo and what to check at each step
- [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md): how a request travels from the phone to the database, with diagrams
- [docs/DEVELOPMENT_LOG.md](docs/DEVELOPMENT_LOG.md): everything done so far, problems hit and decisions taken
- [docs/MVP_SPEC.md](docs/MVP_SPEC.md): the full first version specification
- [docs/ROADMAP.md](docs/ROADMAP.md): later versions (privacy, safety, real time, smarter matching)
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md): Render, publishing the app, renewing the free database, cleaning test accounts
- [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md): the course and the idea

## License

GNU Affero General Public License v3.0, see [LICENSE](LICENSE).
