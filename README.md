# Tangent

[![CI](https://github.com/HaripreethAvarur/Tangent/actions/workflows/ci.yml/badge.svg)](https://github.com/HaripreethAvarur/Tangent/actions/workflows/ci.yml)
[![CodeQL](https://github.com/HaripreethAvarur/Tangent/actions/workflows/codeql.yml/badge.svg)](https://github.com/HaripreethAvarur/Tangent/actions/workflows/codeql.yml)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/HaripreethAvarur/Tangent/badge)](https://securityscorecards.dev/viewer/?uri=github.com/HaripreethAvarur/Tangent)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)
[![Privacy promises tested](https://img.shields.io/badge/privacy-test--backed-brightgreen.svg)](docs/PRIVACY.md)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/HaripreethAvarur/Tangent)

Tangent is an open-source app that nudges two nearby people who share interests to say hi.

When someone with shared interests is physically near you, both phones buzz with one question: "Someone near you shares your interests, want to say hi?". Names are revealed only if both people tap yes, and then they can chat. Nobody ever sees anyone's location, only a rough distance like "within 100 m".

It is a nudge to talk to a stranger on campus, not a dating app.

## What works today

**In the app** (five tabs: Discover, Events, Travel, People, Profile):

- **Onboarding:** a welcome screen, sign up or log in, then pick interests from 20 tags with icons. You stay logged in after closing the app; logging out also invalidates the token on the server.
- **Discover:** an animated radar while you are discoverable. A switch pauses discovery, which deletes your position on the server at once. Friendly location permission help, your current mode (campus or an event), your interests, and a short privacy explanation.
- **About you, matched by meaning:** besides tags, people can answer a few questions in their own words ("What could you talk about for hours?"). A small language model running on the server, for free, compares what people *mean*, so "I build robots" matches "electronics tinkerer" with no shared keywords. An optional AI judge (any free or self-hosted chat-completions service) can refine matches and write one line on why two people might click, shown only after both say yes. Answers are never shown to anyone. People can also add up to 5 topics of their own ("Formula 1", "learning Japanese") with as much writing as they like; long writing is read in full, piece by piece. Every box works with the phone keyboard's microphone, so people can speak instead of type.
- **The buzz:** when someone within 200 m with the app open shares at least one interest (Jaccard similarity at least 0.1), both phones vibrate and a sheet asks "Someone within 50 m shares 1 of your interests. Want to say hi?". Nothing identifying is shown. The same pair is buzzed at most once every 24 hours.
- **Consent and reveal:** only if both say yes within 2 minutes does a celebration sheet show "You matched with Sam! You both like music" with a button straight to the chat. Any no, or no answer in time, reveals nothing.
- **Conference mode (Events tab):** anyone can create an event (1 to 7 days) and gets a 6 character join code to share. While you are in an event you only match with fellow attendees, anywhere within about 500 m. Leaving, or the event ending, returns you to campus mode. **Online events** (a switch when creating one) let attendees match wherever they are, for virtual or hybrid conferences, or for friends in different cities; the buzz says "at your online event" instead of a distance.
- **Alpha testing with demo people:** a server can run 15 labelled demo people ("Maya (demo)") with their own personalities: 10 hackers at an online JacHacks event (code `JACHAX`) and 5 at North Campus buildings. They say yes, chat back in their own voice and accept friend requests, so one person can test everything for real. See [docs/ALPHA_TEST.md](docs/ALPHA_TEST.md).
- **Friends (People tab):** connections and friends are separate. From a chat you can tap **Add friend**; the other person accepts or declines (a decline is never announced). Friends can be removed; the chat stays.
- **Travel mode (Travel tab):** two opt-in switches, "I'm travelling" and "Let visiting friends see I'm here". The phone works out its city on the device and sends only the city name, never GPS. A travelling user sees friends in the same city who chose to be visible, and gets a notice like "Sam is in Chicago too!". Turning both switches off deletes the city at once; it also expires after 12 hours.
- **Chats:** a chat list with last message previews, times and unread badges; bubbles, a growing text box, and messages arriving within 3 seconds.
- **Safety:** block or report anyone from a chat; a block hides everything for both people and they never match again. Unblock from Profile.
- **Matching preferences:** choose how far away people can be (200 m or 1 km; both people's choices must allow it) and quiet hours with no buzzes.
- **Profile:** your details, interests, matching preferences, blocked people, download your data, the source code, delete your account, and log out.

**Behind it:**

- A **FastAPI backend** on Render with PostgreSQL. All paths are also available under `/v1` (the documented, stable API). Everything except health, source, signup and login needs `Authorization: Bearer <token>`.

  | Endpoint | What it does |
  |---|---|
  | `GET /health` | `{"status": "ok"}` |
  | `POST /signup`, `POST /login`, `POST /logout` | accounts; signup and login return a token |
  | `GET /interest-tags`, `GET /profile`, `PUT /profile` | the tag list, and your own name and tags |
  | `POST /location`, `DELETE /location` | send your position (runs matching), or pause discovery |
  | `GET /updates` | everything the phone checks every 5 s in one answer: buzzes, connection ids, unread total, friend requests, event |
  | `GET /matches/pending`, `POST /matches/{id}/answer`, `GET /matches/connected` | buzzes, yes or no, and connections (first name, shared tags, friend status, last message, unread count) |
  | `GET /chat/{match_id}/messages?after_id=0`, `POST /chat/{match_id}/messages` | chat |
  | `GET /friends`, `POST /friends/requests`, `POST /friends/requests/{id}/answer`, `DELETE /friends/{id}` | friends |
  | `POST /events`, `POST /events/join`, `GET /events/current`, `POST /events/leave` | conference mode |
  | `GET /safety`, `POST /safety/block`, `POST /safety/report`, `DELETE /safety/blocks/{id}` | block, report, unblock |
  | `GET /preferences`, `PUT /preferences` | discovery distance and quiet hours |
  | `GET /about`, `PUT /about` | questions answered in your own words, matched by meaning |
  | `POST /account/delete`, `GET /account/export`, `GET /source` | delete my account, download my data, source code |
  | `GET /travel/settings`, `PUT /travel/settings`, `POST /travel/city`, `GET /travel/friends-here` | travel mode |

- **Built to scale to hundreds of users:** database indexes on every frequent lookup, a nearby search the database narrows to a small box before measuring exact distances, all tags read in one query, connection pooling, one combined status check per phone instead of four, and all polling paused while the app is in the background. A background tidy-up every 30 seconds deletes positions older than 2 minutes, expires unanswered buzzes, ends finished events and forgets old travel cities. Login tokens expire after 60 days.
- The phone app is **published through Expo (EAS Update)** and opened in Expo Go.

What is left, and later versions, are listed at the end of [docs/DEVELOPMENT_LOG.md](docs/DEVELOPMENT_LOG.md) and in [docs/ROADMAP.md](docs/ROADMAP.md).

## How it fits together

```mermaid
flowchart LR
    Phone["Phone<br/>Expo Go app"] -- "GPS every 15 s (discovery)<br/>GET /updates every 5 s<br/>city name every 10 min (travel, opt in)" --> Backend["FastAPI backend<br/>(Render)"]
    Backend -- "accounts, matches, chats,<br/>friends, events, cities" --> Database[("PostgreSQL<br/>(Render)")]
    Backend -- "every 30 s: delete old GPS,<br/>expire buzzes, end events" --> Database
    Developer["Developer"] -- "git push" --> GitHub["GitHub repo"]
    GitHub -- "auto deploy" --> Backend
    Developer -- "eas update" --> Expo["Expo update servers"]
    Expo -- "app code" --> Phone
```

## Repository layout

```
backend/
  main.py                    starts the server (python main.py)
  app/
    server.py                builds the FastAPI app, creates tables and indexes, plugs in routes
    settings.py              every number and environment variable in one place
    database/                engine (with pooling), table definitions, table and index creation
    login/ accounts/ profile/ interests/       accounts, tokens, profiles, the tag list
    locations/ proximity/ matching/ consent/   positions, nearby search, matching, yes/yes consent
    chat/                    who may chat, messages, last message, unread marks
    friends/                 friend requests, accepting, friend status, friend lists
    events/                  conference mode: create, join by code, current event
    travel/                  travel switches, city reports, friends in my city
    updates/                 the combined GET /updates answer
    cleanup/                 background tidy-up every 30 s
    routes/                  thin HTTP routes, one file per area
    request_and_response_shapes/   Pydantic models
  tests/                     pytest tests (throwaway SQLite file), including the full demo story
  scripts/                   fake nearby user, live server check, test account cleanup, location viewer
frontend/
  App.tsx                    safe area, login state, navigation
  src/theme/                 the design system: colors, spacing, type, shadows, tag icons
  src/components/ui/         Button, Card, TextField, Avatar, Chip, ToggleRow, Banner, ListRow, EmptyState, ...
  src/components/            BuzzSheet, RevealSheet, TravelToast, ChatBubble, BottomSheet
  src/context/               login, the 5 s updates check, discovery (15 s GPS), travel (city on the phone)
  src/navigation/            splash, onboarding, the five tabs, chat and interest editor on top
  src/screens/               onboarding/, discover/, events/, travel/, people/, profile/
  src/server_calls/          one shared request helper plus one file per backend area
render.yaml                  Render Blueprint (web service plus PostgreSQL)
docs/                        spec, roadmap, deployment guide, development log
```

## Requirements

- Python 3.11 or newer
- Node.js 22.13 or newer (Expo SDK 58 and React Native 0.88 refuse older versions and the dev server crashes with `URL.parse is not a function`; on a Mac, `brew install node@24`)
- The **Expo Go** app on your phone. On an iPhone, sign in to Expo Go with the same Expo account you use on the computer (`npx expo login`), or the project will not open.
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

Check it: open `http://localhost:8000/health`, which should show `{"status":"ok"}`. Interactive API docs are at `http://localhost:8000/docs`: sign up or log in there, copy the token, click **Authorize**, paste it, and every protected route can be tried in the browser.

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

`backend/scripts/fake_nearby_user.py` pretends to be a second person about 30 m from you who always says yes, replies in chat, and accepts friend requests. Every run is a brand-new fake person, so the 24 hour cooldown never gets in the way.

1. Open the app on your phone on the Discover tab, then **press and hold the radar** to see your latitude and longitude.
2. Run, with your numbers:
   ```bash
   cd backend
   ../.venv/bin/python scripts/fake_nearby_user.py --latitude 42.2948 --longitude -83.6990 \
       --server https://<your-service>.onrender.com
   ```
   The fake user "Sam" has the tags AI and machine learning and music (change them with `--tags "music,chess"`). You need at least one tag in common.
3. Within about 20 seconds the script prints `Matched!` and the phone vibrates and shows the buzz sheet. If haptics are off on the iPhone (Settings, Sounds and Haptics), only the popup appears.
4. Tap **Yes, say hi**. The fake user has already said yes, so within about 5 seconds the phone shows "You matched with Sam!".
   To test friends: in the chat tap **Add friend**. The fake user accepts on its next round (about 15 seconds).
   To test travel: start the script with `--city "Ann Arbor|Michigan|United States"` (the city your Travel tab shows), become friends, then turn on **I'm travelling**: Sam appears under "Friends in Ann Arbor".
5. Tap **Say hi** and send a message. The fake user answers within about 3 seconds.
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

Contributions of every size are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md) (setup in about 10 minutes, how the code is written, privacy rules) and pick something from [docs/GOOD_FIRST_ISSUES.md](docs/GOOD_FIRST_ISSUES.md).

- CI checks every pull request: backend lint and tests on SQLite **and PostgreSQL**, the app's typecheck, lint and tests, a Docker build, CodeQL and OpenSSF Scorecard.
- Privacy is part of review: new data needs a row and a linked test in [docs/PRIVACY.md](docs/PRIVACY.md).
- Everyone follows the [Code of Conduct](CODE_OF_CONDUCT.md). Security or privacy problems go through [SECURITY.md](SECURITY.md), never a public issue.
- How decisions are made: [GOVERNANCE.md](GOVERNANCE.md). What changed in each release: [CHANGELOG.md](CHANGELOG.md).
- The reusable core, [`tangent-core`](backend/tangent_core/README.md), can be installed on its own by other projects.

## Documents

- [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md): running the live demo and what to check at each step
- [docs/ALPHA_TEST.md](docs/ALPHA_TEST.md): the real-world alpha test with demo people, step by step
- [docs/ACCESSIBILITY.md](docs/ACCESSIBILITY.md): what works with screen readers and large text, known gaps, how to test
- [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md): how a request travels from the phone to the database, with diagrams
- [docs/DEVELOPMENT_LOG.md](docs/DEVELOPMENT_LOG.md): everything done so far, problems hit and decisions taken
- [docs/MVP_SPEC.md](docs/MVP_SPEC.md): the full first version specification
- [docs/ROADMAP.md](docs/ROADMAP.md): later versions (privacy, safety, real time, smarter matching)
- [docs/SELF_HOSTING.md](docs/SELF_HOSTING.md): run Tangent for your own campus, conference or city, with your own interests and rules
- [docs/PRIVACY.md](docs/PRIVACY.md): every piece of data, how long it is kept, who sees it, and the test that proves each promise
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md): Render, publishing the app, renewing the free database, cleaning test accounts
- [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md): the course and the idea

## License

GNU Affero General Public License v3.0, see [LICENSE](LICENSE).
