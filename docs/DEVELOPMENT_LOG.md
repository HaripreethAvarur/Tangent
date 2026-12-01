# Development log

A complete record of what has been built, why, what went wrong, what was decided, and what the result was. Newest work is at the bottom. Secrets (database passwords and URLs, tokens) are never written here.

## Key facts at a glance

| Item | Value |
|---|---|
| GitHub repo | https://github.com/HaripreethAvarur/Tangent (branch `main`) |
| License | GNU AGPL v3.0 (from the repo's initial commit, never modified) |
| Development machine | University of Michigan Great Lakes cluster (code-server in the browser) |
| Python on Great Lakes | `module load python/3.11.5` (the default `python3` is 3.10, too old) |
| Node on Great Lakes | `module load node.js/22.14.0` |
| Backend host | Render, Blueprint `tangent`, web service `tangent-backend` |
| Backend URL | https://tangent-backend-l33x.onrender.com |
| Database | Render PostgreSQL 18, `tangent-db`, free plan, Oregon, **expires 2026-12-24** |
| Expo account / owner | `haripreeth21` / team `haripreeth21s-team` |
| Expo project id | `e04a2b69-57db-413e-a42f-bfa126dd7c5e` |
| Expo SDK | 58 (React Native 0.88, React 19.3) |
| App delivery | EAS Update, branch `main`, environment `development` |

## Commits so far

| Commit | Date (Eastern) | What |
|---|---|---|
| `8c94468` | 2026-11-02 | Initial commit on GitHub (LICENSE only) |
| `04fb5a4` | 2026-11-24 | Milestone 0: skeleton that talks end to end |
| `a3fc154` | 2026-11-24 | Render Blueprint, PostgreSQL address fix, deployment guide |
| `192381b` | 2026-11-25 | Expo project linked, EAS Update configured |
| `eae9f01` | 2026-11-25 | Milestone 1: phone sends GPS to the server |
| `77c3e60` | 2026-11-25 | README and this development log |
| `1d31d5f` | 2026-11-25 | Milestone 2: signup, login and interest tags |
| `5e64e7c` | 2026-11-25 | Log and README updated for Milestone 2 |
| `921cd14` | 2026-11-26 | Milestone 3: proximity matching and the buzz |
| `2b56fbf` | 2026-11-26 | Log and README updated for Milestone 3 |
| `5b43aaa` | 2026-11-26 | Milestone 4: consent and reveal |
| `b2f490a` | 2026-11-26 | Fake nearby user: new fake person every run |
| `216a07a` | 2026-11-30 | Milestone 5: chat (on branch `feature/chat`) |
| `c54233d` | 2026-11-30 | Merge `feature/chat` into `main` |
| `c0efe18` | 2026-11-30 | Log and README updated for Milestones 4 and 5 |
| `032b468` | 2026-11-30 | Milestone 6: demo ready (on branch `feature/demo-ready`) |
| `3e15c41` | 2026-11-30 | Merge `feature/demo-ready` into `main` |

---

## Milestone 0: skeleton that talks end to end

### Goal
The smallest possible thing that runs on both ends: a FastAPI server with `GET /health`, and a phone app that calls it and shows "Server is ok". This proves the full path phone to server to phone before any real feature is written, as the professor asked ("start with the smallest thing that works end to end").

### What was built
- `backend/main.py`: `python main.py` starts Uvicorn on `0.0.0.0`, port from `PORT` or 8000. `python main.py --with-app` also starts `npx expo start` in `frontend/` as a child process and stops it when the backend stops.
- `backend/app/settings.py`: one place for environment variables.
- `backend/app/server.py`: builds the FastAPI app and plugs in routes.
- `backend/app/routes/health_routes.py`: `GET /health` returns `{"status": "ok"}`.
- `backend/tests/test_health.py` and `backend/pytest.ini` (so `pytest` can import `app` from the backend folder).
- `backend/requirements.txt` with pinned versions: FastAPI 0.115.6, Uvicorn 0.34.0, SQLAlchemy 2.0.36, Pydantic 2.10.4, pytest 8.3.4, httpx 0.28.1.
- `frontend/`: created from the Expo blank TypeScript template. `App.tsx` calls `/health` through `src/server_calls/health_calls.ts` and shows the result. `src/settings/server_address.ts` reads `EXPO_PUBLIC_API_URL`.
- `.gitignore` for Python, Node, `.env` files and SQLite files. `.env.example` files show variable names.

### Problems and what was done
1. **Development happens on Great Lakes, not a laptop.** The default Python there is 3.10 and Node is not on the path. Fix: load `python/3.11.5` and `node.js/22.14.0` modules, and create the virtual environment at the repo root (`.venv`, ignored by git).
2. **The Expo template added extra files.** It created an `AGENTS.md` telling tools to use Expo Router (which conflicts with the "no navigation library in version 1" rule), an editor plugin setting, and Expo's own MIT `LICENSE` naming Expo as copyright holder. All three were removed so the project's own rules and the AGPL license are the only ones that apply. The app was renamed from "frontend" to "Tangent" in `app.json`.
3. **pytest shows one DeprecationWarning** from inside Starlette's test client (`anyio.abc.BlockingPortal`). It comes from a library, not our code, and is harmless. Accepted.
4. **GitHub already had a commit** (the AGPL `LICENSE`). Our work was rebased on top of it so the license stays untouched.
5. **Commits were authored with the cluster hostname email** (`havarur@gl3145...`), which GitHub would not link to the account. Fix: set the repo-local git identity to the GitHub name and no-reply email used by the initial commit.
6. **The first run attempt happened in the Great Lakes terminal**, not on the laptop: `npm` and `npx` were "command not found" (Node module not loaded), and more importantly a phone cannot reach a Great Lakes compute node at all. Compute nodes sit on the university's private network, and inbound connections from outside are blocked. Outbound connections (git, pip, npm) work.
7. **Tunnels were considered and rejected.** Tools such as cloudflared or ngrok would give the cluster a public URL, but exposing a cluster node to the internet is likely against ARC's acceptable use policy and is fragile. Decision: host the backend on Render and deliver the app through Expo's servers (see the next section). Nothing on Great Lakes needs to accept incoming connections.

### Result
`pytest`: 1 passed. A short local run returned `{"status":"ok"}` from `/health`. The TypeScript check (`npx tsc --noEmit`) passed. On the phone the app later showed **"Server is ok"** against the hosted backend (see below).

---

## Hosting setup (pulled forward so everything works from Great Lakes)

### Goal
Make the phone talk to a server reachable from anywhere, so development can continue on Great Lakes without a laptop. This brings part of the original hosting step forward.

### What was built
- `render.yaml`: a Render Blueprint creating a free web service `tangent-backend` (root `backend`, build `pip install -r requirements.txt`, start `python main.py`, health check `/health`, auto deploy on push, `PYTHON_VERSION=3.11.9`) and a free PostgreSQL database `tangent-db`. `DATABASE_URL` is wired from the database automatically.
- `settings.py`: `fix_postgres_address()` rewrites `postgres://` and `postgresql://` addresses to `postgresql+psycopg://`, which SQLAlchemy needs. Three tests in `tests/test_settings.py` cover both prefixes and confirm SQLite addresses are left alone.
- `psycopg[binary]==3.2.3` added to `requirements.txt`.
- `docs/DEPLOYMENT.md`: click-by-click Render guide.
- Expo side: project linked with `eas init --id e04a2b69-...` (adds `extra.eas.projectId` and `owner` to `app.json`), and `eas update:configure` (adds `runtimeVersion` policy `appVersion` and the `updates.url`). This needed the `expo-updates` package. It was not on the original allowed package list, but it only delivers app code to Expo Go and adds no features, so it was accepted.

### Problems and what was done
1. **Guessed Render URL was wrong.** `https://tangent-backend.onrender.com` belongs to someone else (it answered "route doesn't exist"). Render added a suffix because the name was taken. The real URL is `https://tangent-backend-l33x.onrender.com`, taken from the service page.
2. **Expo browser login failed on Great Lakes.** `eas login` opened a browser and then redirected to `localhost:46323` on the cluster, which Safari on the Mac cannot reach ("Safari can't connect to the server"). Fix: the device code login, `eas login --device --non-interactive`: open `expo.dev/oauth/device?user_code=...` in any browser, approve, and confirm the matching number shown. The first code expired unused; a fresh one worked (matching number 71). The login is now saved on the cluster.
3. **`eas update` refused to run non-interactively** without `--environment`. Added `--environment development`.
4. **The first published app pointed at `localhost:8000`.** With `--environment`, EAS loads variables stored on Expo's servers, not the local `frontend/.env`, so `EXPO_PUBLIC_API_URL` was missing and the code fell back to localhost. This was caught by searching the built bundle for the server address before testing on the phone. Fix: store `EXPO_PUBLIC_API_URL=https://tangent-backend-l33x.onrender.com` as a plain text EAS environment variable for development, preview and production, then republish. The rebuilt bundle was checked again and contained the Render address.

### Result
- `https://tangent-backend-l33x.onrender.com/health` returns `{"status":"ok"}` (HTTP 200).
- EAS update group `c0cacae3-b857-4cc7-b4a9-0040594e698c` ("health check against Render"), opened in Expo Go through **Preview** on expo.dev: the phone showed **"Server is ok"**.

### Accepted limits
- Render free web services sleep after 15 minutes without traffic. The first request after that takes up to a minute. Open `/health` a minute before any demo.
- The free database is deleted on **2026-12-24** unless upgraded or recreated from the Blueprint before the final demo.
- Each app change needs `eas update` (about a minute) and a full app restart on the phone. There is no instant reload like a local dev server.
- Database credentials were once exposed in plain text during setup. Rotating them was considered and deliberately skipped because the free database expires on 2026-12-24 anyway. Rotate (Render database page, Credential Rotation, then redeploy the backend) if the database is ever kept longer.

---

## Milestone 1: phone sends GPS to the server

### Goal
The phone reads its GPS position and sends it to the server every 15 seconds while the app is open, and the server stores it. This is the raw material for proximity matching later.

### What was built
Backend:
- `app/database/connection.py`: one shared SQLAlchemy engine from `DATABASE_URL`. For SQLite it turns off `check_same_thread`, because FastAPI answers requests on several threads. `table_list` (a `MetaData`) collects every table.
- `app/database/tables/latest_location_table.py`: the `latest_locations` table (`user_id` primary key, `latitude`, `longitude`, `updated_at` with time zone). Defined with SQLAlchemy Core `Table(...)` rather than ORM classes, to keep to the "no base classes" rule.
- `app/database/create_tables.py`: `create_all_tables()` creates missing tables. Called once in `server.py` at startup.
- `app/locations/save_latest_location.py`: deletes the user's old row and inserts the new one inside a single transaction, stamped with the current UTC time. Delete plus insert was chosen over an "upsert" because it is identical on SQLite and PostgreSQL (upsert noted as a v2 improvement).
- `app/request_and_response_shapes/location_shapes.py`: Pydantic shapes. `user_id > 0`, latitude between -90 and 90, longitude between -180 and 180. Anything else is rejected with HTTP 422 before our code runs.
- `app/routes/location_routes.py`: `POST /location` returns `{"saved": true}`.
- `tests/conftest.py` points tests at a throwaway `tests/test_tangent.db`, deleted at the start of each run. `tests/test_location.py` checks saving, overwriting (still one row, newest values) and rejecting latitude 95.
- `scripts/show_latest_locations.py` prints the table for any `DATABASE_URL`.

Phone app:
- `expo-location` installed (`~58.0.22`). Its SDK 58 API was checked in the installed type definitions before use (`requestForegroundPermissionsAsync`, `getCurrentPositionAsync`, `Accuracy.High`).
- `src/repeating_tasks/useSendLocationEvery15Seconds.ts`: asks permission, reads GPS, shows the coordinates even if the send fails, sends, records the time of the last successful send, and shows readable errors. Sends once immediately, then every 15 seconds; the timer stops when the screen goes away.
- `src/server_calls/location_calls.ts`: `POST /location` with plain `fetch`.
- `src/settings/temporary_user_id.ts`: a random id from 1 to 1,000,000 picked on each app launch, so two phones never overwrite each other before login exists.
- `App.tsx` shows the user id, latitude, longitude, last sent time and any problem in red.

### Problems and what was done
1. **The first publish of the new app was interrupted** when the working session ended. `eas update:list` showed it had not landed, so it was run again. Update group `e85a8aae-8054-4286-ac72-f324db646fca` ("send GPS every 15 seconds"), with the Render address confirmed in the bundle.
2. **Checking the hosted database from Great Lakes timed out.** A direct port test showed the cluster blocks outgoing connections to port 5432 (GitHub on 443 works). Decision: database inspection is done from the Mac.
3. **On the Mac, `brew` was not installed**, so `psql` was not available. Fix: `pip install "psycopg[binary]"` in the existing conda Python and a one line Python query instead.
4. **`read -s -p` failed on the Mac** ("no coprocess") because macOS uses zsh, where `-p` means something else. Fix: zsh syntax `read -s "DATABASE_URL?DB URL: "`.

### Result
- `pytest`: 7 passed (health 1, settings 3, location 3). TypeScript check passed. Every Python file is under 32 lines of code.
- Render redeployed about 60 seconds after the push. Against the live server: a test position for user `999999` returned `{"saved":true}`; latitude 95 returned HTTP 422.
- Query on the hosted PostgreSQL database from the Mac:
  ```
  (999999, 42.27756, -83.73823, 2026-11-25 05:11:53 UTC)     test row sent from the cluster
  (195319, 42.29481..., -83.69900..., 2026-11-25 05:26:52 UTC)   the real phone
  2 rows
  ```
  The phone's position reached the database through the hosted backend. Milestone 1 is done.

### Accepted limits
- Every app launch gets a new random user id, so each launch leaves a new row. Fixed when login replaces the random id, and old rows will be deleted automatically once the 2 minute cleanup exists.
- Location is only sent while the app is open and on screen (no background location in version 1).
- The server stores raw GPS for each user (the privacy version on the roadmap replaces this with H3 cells).

---

## Milestone 2: signup, login and interest tags

### Goal
Real accounts. A user signs up with email, password and first name, picks interest tags from a fixed list, and stays logged in after closing the app. Locations are stored under the real account instead of a random id. Interest tags are what matching will compare later.

### What was built
Backend:
- `app/database/tables/user_table.py`: `users` (id given by the database, unique lowercase email, first name up to 40 characters, password hash, interest tags as comma separated text, created at).
- `app/database/tables/login_token_table.py`: `login_tokens` (random token as primary key, user id linked to `users.id`, created at). One row per login, so one user can be logged in on several phones.
- `app/login/password_hashing.py`: PBKDF2 with SHA-256 from Python's standard `hashlib`, 200,000 rounds and a random 16 byte salt per password. Stored as `pbkdf2_sha256$rounds$salt$hash`. Checking uses `hmac.compare_digest` so timing does not reveal anything. The password itself is never stored.
- `app/login/login_tokens.py`: tokens from `secrets.token_urlsafe(32)` (about 43 random characters) and a lookup from token to user id.
- `app/login/current_user.py`: a FastAPI dependency that reads `Authorization: Bearer <token>`. Any route that uses it answers 401 without a valid token.
- `app/accounts/create_account.py` and `app/accounts/check_login.py`: emails are trimmed and lowercased, so `Hari@UMich.edu` and `hari@umich.edu` are the same account. Login gives the same "Wrong email or password" answer for an unknown email and a wrong password, so nobody can probe which emails are registered.
- `app/interests/interest_tag_list.py`: the fixed list of 20 tags from the spec.
- `app/profile/read_profile.py` and `app/profile/update_profile.py`: read and change your own name and tags. Repeated tags are dropped, order is kept, and tags outside the fixed list are refused.
- New endpoints: `POST /signup` and `POST /login` (both return a token), `GET /interest-tags`, `GET /profile`, `PUT /profile`. Everything except health, signup and login needs a token.
- `POST /location` no longer takes `user_id` in the body. The user comes from the token, so nobody can send a position for someone else.
- Validation: email must look like `something@something.something` (400 otherwise, with a friendly message), password 8 to 128 characters, first name 1 to 40 characters (422 otherwise). Spaces around text are trimmed.
- Tests (14 new): password hashing (right password, wrong password, salt makes equal passwords hash differently), signup returns a token, duplicate email refused even with different capitals (409), right password logs in, wrong password refused (401), bad email and short password refused, tag list has 20 tags, new profile has no tags, saving tags drops repeats, unknown tag refused (400), and every protected endpoint refuses a missing or made up token (401). `tests/signup_helper.py` creates a fresh user with a unique email for each test.

Phone app:
- `expo-secure-store` installed (`~58.0.3`, its config plugin was added to `app.json` automatically). The token is kept in the phone's encrypted storage (iOS Keychain, Android Keystore).
- `src/server_calls/call_server.ts`: one helper for every request. Adds the token header, and turns failures into `{ status, message }` with a readable message (status 0 means the server could not be reached).
- `src/server_calls/login_calls.ts`, `profile_calls.ts`, and `location_calls.ts` (now sends the token instead of a user id).
- `src/saved_login/login_token_storage.ts`: save, read and delete the token.
- Screens: `StartingScreen` (checks the saved token with `GET /profile`; a 401 deletes it and shows signup; a network problem keeps it and offers "Try again"), `SignupScreen`, `LoginScreen`, `InterestPickerScreen` (tappable tags, at least one required), `NearbyScreen` ("Hi <name>", your interests, coordinates, last sent time, Edit interests, Log out). `src/components/InterestTagButton.tsx` and shared `src/screens/screen_styles.ts`.
- `App.tsx` only switches screens with one `currentScreen` variable (no navigation library). After signup or login the token is saved and the starting check decides between the tag picker (no tags yet) and Nearby.
- Removed: `src/settings/temporary_user_id.ts` (replaced by login) and `src/server_calls/health_calls.ts` (the starting check now proves the server works).

### Problems and what was done
1. **Render can be asleep when the app opens**, which makes the first request take up to a minute. The starting screen says "Connecting (can take a minute if the server was asleep)" and offers "Try again" instead of logging the user out on a network problem. Only a real 401 from the server clears the saved login.
2. **FastAPI validation errors are hard to read on a phone** (a list of objects). `call_server.ts` turns them into one line like `password: String should have at least 8 characters`. The email check returns its own plain message because a regular expression error would be unreadable.
3. **Old location rows still have random ids** from before login existed (for example `195319`, `999999`). They do not belong to any account and are left in place. The 2 minute cleanup planned for the next step removes them automatically.
4. **A GUI database viewer was considered** (TablePlus, DBeaver, pgAdmin, Postico). Render itself has no table browser, and a VS Code extension would run on Great Lakes where port 5432 is blocked. Decision: keep using the Python query from the Mac. The query that shows users, logins and locations is in the README.

### Result
- `pytest`: 21 passed. TypeScript check passed. Every file stays under the 60 line limit.
- Render redeployed about 40 seconds after the push. Checks against the live server and the hosted PostgreSQL database:
  - signup 200, same email again 409 "An account with this email already exists"
  - wrong password 401 "Wrong email or password", right password 200
  - `GET /interest-tags` returned the 20 tags
  - `PUT /profile` with music and chess returned the updated profile
  - `POST /location` with the token returned `{"saved":true}`; without a token 401 "Please log in first"
  - These checks left one test account, `livecheck_...@example.com` named "Check", in the database.
- EAS update group `9e000a88-7ca5-492b-a826-d515aac64a17` ("signup, login and interest tags"), with the Render address confirmed in the bundle.
- On the phone: confirmed working. Signed up as user 2 (Haripreeth) with AI and machine learning, photography, open source and travel; stayed logged in after reopening the app. The database query from the Mac showed user 2 with one login and its position stored under id 2 (no longer a random id).

### Accepted limits
- Login tokens never expire, and logging out only forgets the token on the phone (the server copy stays). Noted as v2.
- No email verification: any address that looks like an email is accepted. The U-M email check is on the roadmap (version 3).
- Logging in again creates a new token each time; old ones stay valid.

---

## Milestone 3: proximity matching and the buzz

### Goal
The core Tangent moment. When two people with the app open are within 200 m and share at least one interest, the server pairs them, and both phones buzz with "Someone within 50 m shares 1 of your interests. Want to say hi?". Nobody learns who the other person is at this stage.

### What was built
Backend:
- `app/settings.py`: all matching numbers in one place. Radius 200 m, position fresh for 120 s, minimum Jaccard 0.1, pair cooldown 24 h, unanswered buzz hidden after 120 s.
- `app/proximity/distance_in_meters.py`: the haversine formula (Earth radius 6,371,000 m), so distances follow the Earth's curve.
- `app/proximity/distance_bucket.py`: exact meters become "within 50 m", "within 100 m" or "within 200 m". The exact distance is never sent to a phone.
- `app/proximity/nearby_users.py`: loads other users' positions newer than 120 s, computes the distance to each in Python, keeps those within 200 m, closest first. Simple on purpose; v2 narrows the search with H3 cells first.
- `app/locations/delete_old_locations.py`: deletes every position older than 120 s on each location update. The server never holds GPS data longer than 2 minutes.
- `app/database/tables/match_table.py`: `matches` (id, first_user_id always the smaller id, second_user_id, shared tags, distance bucket, both answers starting as `waiting`, status starting as `pending`, created at).
- `app/matching/jaccard_similarity.py`: shared tags divided by all distinct tags. Hari (music, AI) and Sam (music, chess) score 1 / 3.
- `app/matching/pair_cooldown.py`: `ordered_pair` puts the smaller id first so each pair has one spelling; `pair_was_matched_recently` checks for any match of the pair in the last 24 hours, whatever its status.
- `app/matching/create_matches.py`: runs after every location update. For each nearby user: shared tags (in the fixed list order), at least one shared tag, Jaccard at least 0.1, not in cooldown, then insert a pending match.
- `app/matching/read_pending_matches.py` and `GET /matches/pending`: my matches that are still `pending`, still waiting for my answer, and younger than 120 s. Each item has only `id`, `distance_bucket` and `number_of_shared_tags`. No name, email, user id or tag names.
- `POST /location` now does three things: save my position, delete old positions, create matches.
- `scripts/fake_nearby_user.py`: logs in (or signs up the first time) a fake user, sets its tags (default AI and machine learning, music), sends a position about 30 m north of given coordinates every 15 s, and says yes to each new pending match (prints a note while the answer endpoint does not exist yet). `--email` picks a different fake person, which is how to get past the 24 h cooldown when testing again.
- Tests (13 new): distance (same point 0 m, one degree of latitude about 111,195 m, a 30 m campus gap), buckets including the 50 m edge, Jaccard (identical, disjoint, the demo pair 1/3, empty sets), two users 30 m apart see one identical match "within 50 m" with 1 shared tag, a pending match contains only the three allowed keys and no name, email or tag, no match without a shared tag or at 300 m, three rounds of updates still give one match (cooldown), and a position aged 3 minutes is neither matched nor kept. Each matching test uses its own far apart coordinates so users from different tests never meet.

Phone app:
- `src/server_calls/match_calls.ts`: `GET /matches/pending`.
- `src/repeating_tasks/useCheckForMatchesEvery5Seconds.ts`: checks every 5 s. A match id not seen before triggers `Vibration.vibrate([0, 400, 200, 400])` and becomes the current buzz. Each match buzzes only once per app session. A failed check is ignored; the next one comes 5 s later.
- `src/components/BuzzPrompt.tsx`: a popup over a dimmed screen with the message, "Want to say hi?", and No and Yes buttons. Both buttons only close the popup for now; sending the answer is the next step.
- `NearbyScreen.tsx` runs both loops (location every 15 s, matches every 5 s) and shows the popup.

### Problems and what was done
1. **`test_matching.py` reached 59 lines of code**, right at the 60 line limit. The stale position test was moved to its own file, `tests/test_old_location_cleanup.py`.
2. **First phone test: the fake user matched but the phone showed nothing.** The script printed "Matched!", which proved the server found the phone's fresh position and created the match. The phone was still running the previous app version: Expo Go downloads a new update in the background on one launch and applies it on the next, so reopening once is often not enough. On top of that, a pending match is only shown for 120 s, and the same pair is then in the 24 h cooldown. Fix: fully close Expo Go, open the new update directly through **Preview** on expo.dev, and run the script again with a new fake person (`--email fake2@example.com`).
3. **The popup appeared but the phone did not vibrate.** The iPhone had haptics turned off (Settings, Sounds and Haptics). Not a code problem. With haptics on, the vibration plays.

### Result
- `pytest`: 34 passed. TypeScript check passed.
- Render redeployed about 60 s after the push. Live check with two throwaway users placed 30 m apart at latitude 0.5, longitude 0.5 (open ocean, so they could not match a real user): both saw the same single match `{"id": 1, "distance_bucket": "within 50 m", "number_of_shared_tags": 1}`; another update did not create a second match.
- EAS update group `28e7673d-9737-4bc9-9b2b-8c8cdf823136` ("proximity matching and the buzz").
- On the phone, with the fake user `fake2@example.com` (AI and machine learning, music) 30 m north of the phone: the script printed "Matched! within 50 m, 1 shared tag(s)" and the phone showed **"Someone within 50 m shares 1 of your interests. Want to say hi?"**. Tapping Yes closed the popup, as intended for this step.
- Test accounts left in the database: `livecheck_LiveA_...`, `livecheck_LiveB_...` (example.com), `fake.nearby@example.com` and `fake2@example.com` (both "Sam").

### Accepted limits
- Yes and No do nothing on the server yet.
- Matching runs inside the location request, so a very busy area would make that request slower (v2: background job, H3 cells).
- Two location updates at exactly the same moment could in theory create the same match twice (v2: a unique rule in the database).
- A phone only learns about a new update on the second launch after publishing; opening through Preview is the reliable way while testing.

---

## Milestone 4: consent and reveal

### Goal
Nothing is revealed unless both people agree. Yes and No in the buzz popup are sent to the server. If both say yes within 2 minutes the match becomes connected and each person sees only the other's first name and shared interests. Any no, or no answer in time, reveals nothing.

### What was built
Backend (`app/consent/`):
- `match_status.py`: a tiny state machine. Answers are `waiting`, `yes`, `no`. Status starts `pending` and can move only to `connected` (both yes), `declined` (any no) or `expired` (120 s passed). Those three are final; nothing moves out of them. `status_after_answers` and `can_move` are plain functions.
- `expire_old_matches.py`: one UPDATE that moves pending matches older than 120 s to `expired`. Runs before every read of matches and before every answer, so a late yes can never connect.
- `answer_match.py`: expires old matches, then in one transaction reads the match with a row lock (`with_for_update`, so two answers arriving at the same moment on PostgreSQL cannot overwrite each other), checks the user is in the match, checks it is still pending and that this user has not answered, saves the answer and the new status.
- `read_connected_matches.py`: joins the users table a second time (as "other_user") to fetch only the other person's first name, for connected matches the user is part of. Never email, user id or location.
- New endpoints: `POST /matches/{id}/answer` with `{"answer": "yes"}` or `"no"` returns the new status; `GET /matches/connected` returns `id`, `other_first_name`, `shared_tags`. Someone else's match, or a match id that does not exist, gives the same 404 "Match not found", so nobody can probe other people's matches. Answering twice, or after the match is final, gives 409 with the reason (for example "This match is already expired").
- `scripts/fake_nearby_user.py` now really says yes and prints the resulting status.
- Tests (10 new): state machine (yes plus yes connects, any no declines even before the other answers, one yes keeps waiting, final states cannot move), yes plus yes through the API reveals first names and the shared tag to both and nothing after only one yes, a no declines and reveals nothing, no answering twice or after the decision, a stranger gets 404 and sees no connections, a match aged 121 s expires and a late yes gets 409 "expired", a match aged 100 s can still connect.

Phone app:
- `BuzzPrompt` sends Yes or No to the server. If I said yes first it shows "Waiting for them to say yes (up to 2 minutes)...". Errors such as an expired match are shown in the popup.
- `useCheckForConnectionsEvery5Seconds`: checks `GET /matches/connected` every 5 s. The first check only remembers existing connections; any connection that appears later vibrates the phone and opens the reveal popup.
- `RevealPrompt`: "You matched with Sam! You both like AI and machine learning. They are close by. Go say hi!"
- `ConnectedListScreen` ("My connections") and a button for it on the Nearby screen.
- iOS can show only one popup at a time, so when the reveal appears the buzz popup is closed. Each buzz popup is keyed by match id so text from an earlier buzz never carries over.

### Problems and what was done
1. **Retesting gave no popup.** Rerunning the fake user with an email already used (`fake2`, `fake3`) means the same pair as before, which the 24 hour cooldown correctly blocks. Fix (`b2f490a`): the script now creates a brand-new fake person with a random email on every run unless `--email` is given, the account setup moved to `scripts/fake_user_account.py` to keep files small, and after 30 s without a match the script prints what to check (app open on Nearby with a recent Last sent, within 200 m, a shared interest).

### Result
- `pytest`: 44 passed. TypeScript check passed.
- Live check on Render with two throwaway users at latitude -0.5: nothing connected after one yes (`pending`), `connected` after the second yes, and each saw only the other's first name and `["music"]`.
- EAS update group `2dcc626a-fd4e-4d71-8974-b38da23598c0` ("consent and reveal").
- On the phone: the buzz popup appeared for the first test; the retest problem above was found and fixed. A full yes plus yes reveal on the phone ("You matched with Sam") had not been reported back at the time of writing.

### Accepted limits
- Matches expire only when someone reads or answers matches (v2: a scheduled job).
- There is no way to undo a connection yet (block and report is on the roadmap).

---

## Milestone 5: chat (built on the branch `feature/chat`, merged into `main`)

### Goal
Once two people are connected they can message each other. Only those two people can read or write in that chat. Messages are short (at most 500 characters), and the phone asks for new ones every 3 seconds, downloading only what is new.

### Why a branch
The project rule is that `main` must always run. Chat was built on `feature/chat`, tested there (49 tests passing), then merged into `main` with a merge commit so the history shows the feature as one unit. The branch is also on GitHub. This is the same flow a teammate will use for a new feature.

### What was built
Backend:
- `app/database/tables/chat_message_table.py`: `chat_messages` (id, match_id, sender_user_id, text, created_at). Ids only grow, which is what makes `after_id` work.
- `app/chat/chat_access.py`: the one rule both chat functions share. A match that does not exist or is not mine raises `LookupError` (404 "Chat not found"); a match that exists but is not connected raises `PermissionError` (403 "Chat opens only after you both said yes").
- `app/chat/send_message.py`: checks access and inserts in one transaction, returns the saved message.
- `app/chat/read_messages.py`: messages with id above `after_id`, oldest first, at most 200 per request. Each message is `{id, text, sent_by_me, created_at}`: the phone learns only "me or not me", never a user id. Times are labelled UTC (SQLite forgets the time zone, so it is added back).
- `app/request_and_response_shapes/chat_shapes.py`: text 1 to 500 characters, spaces trimmed, so a message of only spaces is rejected.
- `app/routes/chat_routes.py`: `GET /chat/{match_id}/messages?after_id=0` and `POST /chat/{match_id}/messages`.
- `scripts/fake_user_chat.py`: once connected, the fake user prints your messages and answers each new batch with one automatic reply ("Hi! I am a fake test user, but nice to meet you :)"). It never replies to its own reply. Replies come on its next 15 s round.
- Tests (5 new): `after_id` returns only newer messages and marks who sent them, no chat before both said yes (403), strangers get 404 for reading and sending, exactly 500 characters is fine but 501 and only spaces are rejected. `tests/test_full_flow.py` runs the whole demo script through the API: two sign ups, 30 m apart, both see the same buzz "within 50 m, 1 shared tag", both say yes, Hari sees "Sam" and `music`, they exchange two messages and Sam sees them in order with the right sides, and meeting again gives no second buzz.

Phone app:
- `src/server_calls/chat_calls.ts`: `getMessages` and `sendMessage`.
- `src/repeating_tasks/useCheckForMessagesEvery3Seconds.ts`: keeps the newest message id and asks only for newer ones every 3 s. A guard stops two checks running at once (which would download the same messages twice). After sending, it checks immediately so my message appears at once. It does not add my message locally, because that could skip a message the other person sent a moment earlier.
- `src/components/ChatBubble.tsx`: mine on the right in blue, theirs on the left in grey, with the time.
- `src/screens/ChatScreen.tsx`: Back button and name at the top, the messages (scrolls to the newest), a text box limited to 500 characters and Send.
- Tapping a person in **My connections** opens the chat. The "You matched" popup now has **Say hi in chat**.

### Problems and what was done
1. **A first attempt at updating this log ran its steps in the wrong order** (the edit script tried to read the new text before it was written). It stopped with an error before writing anything, so the log was not damaged, and it was rerun in the right order.

### Result
- `pytest`: 49 passed on the branch and again on `main` after the merge. TypeScript check passed. All files under 60 lines.
- Render redeployed about 40 s after pushing `main`. Live check with two throwaway users at latitude -1.5: sending before both said yes gave 403; after both said yes, A sent "Hi B, coffee?" (`sent_by_me: true`), B replied "Sure!", reading with `after_id` returned only "Sure!" with `sent_by_me: false`; a 501 character message gave 422.
- EAS update group `da5cb6a6-19d3-4ecb-9e4d-bc2195d7010b` ("chat between connected people").
- On the phone: not yet confirmed at the time of writing. To check: run the fake user, say yes, tap "Say hi in chat", send a message, and the fake user's reply appears within about 15 seconds.

### Accepted limits
- Chat uses polling every 3 s instead of instant delivery (v4: WebSockets).
- No notifications for new messages when the chat screen is closed (v4: push notifications).
- No unread counts, read receipts, deleting messages or blocking yet.

---

## Milestone 6: demo ready (built on the branch `feature/demo-ready`, merged into `main`)

### Goal
Make the demo script in `docs/MVP_SPEC.md` pass reliably against the hosted server, and give the tools and documents needed to run, check, explain and clean up before the demo. Most of the original hosting work (Render, PostgreSQL, the `postgres://` fix, `psycopg`) was already done early, in the hosting setup section above.

### A real bug found by reading the demo script
Demo step 7 says the `latest_locations` table should be empty a couple of minutes after the phones close. With the code so far that would have failed: old positions were only deleted when some phone sent a new position, so once every phone was closed nothing ever deleted the last rows. The same gap meant unanswered matches only expired when someone read their matches.

### What was built
- `app/cleanup/regular_cleanup.py`: a background loop started with the server (FastAPI `lifespan`). Every 30 seconds (`CLEANUP_EVERY_SECONDS` in `settings.py`) it deletes positions older than 2 minutes and expires pending matches older than 2 minutes, even when no phone is sending anything. The database work runs in a thread so requests are not blocked, and an error is printed and retried instead of stopping the loop. v4 replaces it with Redis keys that expire on their own.
- `tests/test_regular_cleanup.py` (2 tests): positions aged 3 minutes are deleted and the pending match becomes expired after one cleanup run, with no location update from anyone; and the server starts and stops cleanly with the loop running.
- `scripts/check_live_server.py`: signs up two throwaway users in the open ocean (latitude -20, longitude -20) and checks, with PASS or FAIL per step, every demo promise: server awake, buzz "within 50 m" with nothing identifying, yes plus yes connects, first name and shared tag revealed, chat delivered, no second buzz. Also wakes a sleeping Render server.
- `scripts/delete_test_accounts.py`: finds accounts ending in `@example.com` (the fake user and the live check) and deletes them with their chat messages, matches, tokens and positions in one transaction. Without `--yes` it only lists them.
- `docs/DEMO_SCRIPT.md`: the day before, ten minutes before, the seven demo steps with what to check at each, what to say, a one phone rehearsal, and a troubleshooting table.
- `docs/HOW_IT_WORKS.md`: the "understand it" walkthrough with Mermaid diagrams: the big picture, one location update file by file, which files call which, the consent state machine, the buzz and reveal, chat with `after_id`, login, short-lived data, and five things to explain to the professor.
- `docs/DEPLOYMENT.md` rewritten: Render, publishing the app with EAS Update, renewing the free database before 2026-12-24 (upgrade, or delete and recreate through Blueprint sync), and cleaning test accounts.
- README: the background tidy-up, the new folders and scripts, a "Check a live server" section, and links to the new documents.

### Problems and what was done
1. **The demo step 7 bug** described above, fixed by the background cleanup.
2. **The cleanup script needs direct database access,** which Great Lakes blocks (port 5432). It is documented to run on a Mac with the repo, `sqlalchemy` and `psycopg`, entering the URL without echoing it.
3. **Knowing when Render finished redeploying.** This change added no new endpoint to watch for, so the check waited about 70 seconds (longer than every earlier redeploy) before running the live check.

### Result
- `pytest`: 51 passed on the branch and again on `main` after the merge. All files under 60 lines.
- The two scripts were first tried against a throwaway local server: the live check passed all six steps; the cleanup listed the two `livecheck` accounts without deleting, then deleted them and all their matches and messages with `--yes`, and left a real `@umich.edu` account untouched.
- Against Render after the merge, `check_live_server.py` printed PASS for all six steps and **ALL PASSED**.
- No app change in this step, so no new EAS update was needed.

---

## What is left

Every feature in the version 1 spec is built, tested and live. Before the demo:

1. **Test on the phone** (not yet reported): the reveal ("You matched with Sam") and chat with the fake user, then the full two phone demo in `docs/DEMO_SCRIPT.md`.
2. **Renew the database** before **2026-12-24** (`docs/DEPLOYMENT.md`).
3. **Delete the test accounts** with `scripts/delete_test_accounts.py`, then sign up the two demo accounts.
4. **On demo day,** run `scripts/check_live_server.py` ten minutes before to wake the server.

Known version 1 limits, each noted as v2 or later in the code: tokens never expire and log out only forgets the token on the phone, matching runs inside the location request, the coordinates are shown on the Nearby screen as developer details, chat and buzz use polling, and there is no blocking yet.

After version 1:

- **Features a teammate can take on a branch** (`docs/ROADMAP.md`): block and report, a distance setting per user, quiet hours, conference mode.
- **Later versions:** 2 privacy (H3 cells instead of raw GPS, rotating session ids), 3 safety (block, report, U-M email check), 4 real time (push notifications, WebSocket chat, Redis), 5 smarter matching (bios and sentence embeddings), 6 local LLM scoring with guardrails, 7 scale and single sign-on.
