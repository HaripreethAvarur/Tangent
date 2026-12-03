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
| `bd89464` | 2026-11-30 | Log updated for Milestone 6 |
| `a9330d4` | 2026-11-30 | Merge `feature/scalability` |
| `641115b` | 2026-11-30 | Merge `feature/friends` |
| `7c9e8d7` | 2026-11-30 | Merge `feature/events` (conference mode) |
| `ec0fcaa` | 2026-11-30 | Merge `feature/travel` (travel mode, unread badges, `/updates`) |
| `be8b47c` | 2026-11-30 | Merge `feature/new-ui` (redesigned app) |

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

## Milestone 5, parallel version: chat on the teammate's `chat` branch

Built by a teammate on the `chat` branch, on top of milestone 4 (consent and reveal).

### Goal
Once both people said yes, they can message each other in the app. The phone checks for new messages every 3 seconds, as the MVP spec says. Only the two people in a connected match can read or send.

### What was built
Backend:
- `app/database/tables/chat_message_table.py`: `chat_messages` (id, match_id, sender_user_id, text, created_at), with an index on `match_id` because every read looks up one chat.
- `app/chat/check_chat_access.py`: the one rule every chat action checks first. Someone else's or an unknown match raises `LookupError` (404, with the same message for both so nobody can probe other people's matches). A match that is mine but not `connected` raises `ValueError` (409, saying "this match is pending", "declined" or "expired").
- `app/chat/send_message.py` and `app/chat/read_messages.py`. Reads return messages newer than `after_id`, oldest first, at most 100 at a time; the phone asks again with the last id for the rest.
- Each message goes to the phone as `{id, text, sent_by_me, created_at}`. `sent_by_me` replaces the sender's user id, which never leaves the server.
- `GET /chat/{match_id}/messages?after_id=0` and `POST /chat/{match_id}/messages` in `app/routes/chat_routes.py`. Text is trimmed; empty, only spaces or over 500 characters gives 422, and a negative `after_id` gives 422.
- `app/settings.py`: `MAX_CHAT_MESSAGE_CHARACTERS = 500` and `CHAT_MESSAGES_PER_READ = 100`.
- `scripts/fake_chat_replies.py`: the fake nearby user now answers every message within about 3 seconds (its 15 second wait is split into 3 second chat checks). It lives in its own file because `fake_nearby_user.py` was close to the 60 line limit.
- Tests (6 new): both people send and read in order with the right `sent_by_me`; `after_id` returns only newer messages; text comes back trimmed and with only the four allowed keys and a UTC time; a stranger gets 404 for reading and sending; no chat while pending (409) or after a no (409, "declined"); empty, only spaces and 501 characters are rejected while exactly 500 is fine. New helpers in `signup_helper.py`: `connected_pair`, `send_chat`, `read_chat`. Chat tests use latitudes 50 to 55.

Phone app:
- `src/server_calls/chat_calls.ts`: the two chat endpoints.
- `src/repeating_tasks/useCheckForMessagesEvery3Seconds.ts`: asks only for messages after the last id it has. A message I send is shown straight away from the server's answer and skipped when the next check returns it again.
- `src/screens/ChatScreen.tsx`, `src/components/ChatHeader.tsx` (Back, first name, "You both like ...") and `src/components/ChatBubble.tsx` (mine on the right in blue, theirs on the left in grey, with the time in the phone's time zone). The text box stops at 500 characters; Send is disabled while empty or sending; a failed send keeps the typed text and shows the reason.
- My connections: the whole card opens the chat. It is announced to screen readers as a button ("Chat with Sam", hint "Opens your messages"), shows "Tap to chat ›", and darkens while pressed.
- The reveal popup has a new **Say hi** button that opens the chat directly.
- `App.tsx` has a `chat` screen and remembers whose chat is open. Back from a chat goes to My connections.
- New packages, all added with `npx expo install` so they match Expo Go: `react-native-safe-area-context` (notch and home bar sizes), `react-native-keyboard-controller` with `react-native-reanimated` and `react-native-worklets` (the message bar follows the keyboard).

### Problems and what was done
1. **`npm install` warned about the Node version, and the Expo dev server crashed with `URL.parse is not a function`** as soon as the phone connected. Expo SDK 58 and React Native 0.88 need Node 22.13 or newer; the laptop had Node 20.12. Fix: `brew install node@24 && brew link --overwrite --force node@24`, reinstall `node_modules`, restart Expo. The README requirement was updated.
2. **Expo Go on iPhone refused to open the project**: "You need to be signed in to Expo Go and Expo CLI". Proceeding anonymously does not work on iOS. Fix: sign in to Expo Go on the phone and run `npx expo login` on the laptop with the same account. Noted in the README.
3. **The API docs page (`/docs`) cannot send the login token.** The routes read the `authorization` header directly, and Swagger UI silently drops a header with that name, so every try answered 401 "Please log in first". Manual testing used `curl` with `-H "Authorization: Bearer $TOKEN"` instead. A real Authorize button would need a change in `login/current_user.py`; left for the owner to decide.
4. **SQLite returns stored times without a timezone** (PostgreSQL keeps it), so a phone could show local message times wrongly when testing locally. `read_messages.py` labels them UTC; a test checks the time ends in `Z` or `+00:00`.
5. **On the phone, the message bar sat too low and touched the keyboard, and the header was squeezed under the notch.** React Native's `KeyboardAvoidingView` sets its own bottom padding, which replaced the screen's padding, and the first version guessed the notch size. Fix: real safe area sizes, padding on an inner view.
6. **The keyboard appeared before the message bar moved.** The built in keyboard view starts its own JavaScript animation a moment after iOS starts the keyboard's. Fix: `react-native-keyboard-controller`. The bar's bottom space is worked out on the UI thread on every frame as 12 points above whichever is taller, the keyboard or the home bar.
7. **`ChatScreen.tsx` reached 63 lines of code**, over the 60 line limit. The header moved to `components/ChatHeader.tsx`.

### Result
- `pytest`: 50 passed. TypeScript check passed. Every changed file is under the 60 line limit.
- Local end to end check on a throwaway server: a scripted phone and the fake user matched, both said yes, the phone sent "hi Sam!", and the fake user's reply arrived about 50 ms later.
- With the real phone and the local backend: matched with the fake user, said yes, sent "hi Sam!" with `curl` and read back both messages (mine with `sent_by_me: true`, Sam's with `false`). Then in the app: opened the chat from Sam's card and checked the layout with the keyboard open and closed.
- Not yet checked on the hosted Render server or with an EAS update; that happens after the branch is reviewed and merged into `main`.

### Accepted limits
- New messages are only noticed while the chat screen is open: no unread count and no notification (v4 in the roadmap: push notifications and WebSocket chat).
- While a chat or My connections is open, the Nearby screen is not shown, so the phone stops sending its position and checking for buzzes. My connections already worked this way.
- Messages are kept as long as the match exists; there is no way to delete one yet.
- Reusing a fake person with `--email` makes it reply to messages from earlier runs too.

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

## Version 2 upgrade: scale, friends, conference mode, travel mode, and a redesigned app

### Goal
Move from a class demo towards a real MVP that hundreds of people can use: a much better and more professional app, a backend ready for many users, and the two features the professor asked for, conference mode and a city/travel mode.

### Decisions taken (2026-11-30)
- **New UI packages approved**, replacing the version 1 limit of `expo-location` and `expo-secure-store`: React Navigation (native, bottom tabs, native stack), `react-native-screens`, `react-native-safe-area-context`, `@expo/vector-icons`, `expo-haptics`, `expo-linear-gradient`. The "no navigation library" rule from version 1 no longer applies.
- **Friends are separate from connections.** Connecting (both said yes) does not make two people friends. One sends a friend request from the chat, the other accepts.
- **Hosting stays on the free Render plan** for now. The code is made scale-ready; moving to a paid plan is a later click.
- **Events: anyone can create one, attendees join by code.** Inside an event people match only with fellow attendees, within about 500 m (the venue).
- **Travel mode is city level only and opt in.** The phone turns GPS into a city name on the device; only the name is sent.

Each part was built on its own branch, tested, merged into `main` and pushed: `feature/scalability`, `feature/friends`, `feature/events`, `feature/travel`, `feature/new-ui`.

### 1. Scalability (`dd210a9`, merged `a9330d4`)
- **Indexes** on every frequent lookup: positions by latitude and by time, matches by pair, by second user and by status and time, chat messages by chat and id, tokens by user. `create_tables.py` also adds missing indexes to tables that already exist, which matters on Render where the tables were created by the older code. Checked by creating a database with the old code and then starting the new code: all 7 indexes appeared.
- **Nearby search narrowed by the database:** instead of loading every fresh position and measuring each in Python, the query first keeps only positions inside a small latitude and longitude box around the user (wider in longitude towards the poles), then measures exact distances for those few.
- **Tags for all nearby people in one query** instead of one query per person.
- **Connection pooling** for PostgreSQL (5 kept open, 10 extra in a rush, checked before use, renewed every 5 minutes) and a `WEB_CONCURRENCY` setting for more server processes on a bigger plan.
- **Sessions:** login tokens expire after 60 days; `POST /logout` deletes the token on the server.
- **Pause discovery:** `DELETE /location` deletes my position at once.
- Tests (4 new): log out makes the token useless, a 61 day old token is refused, a paused user is not matched, the indexes exist.

### 2. Friends (`1688def`, merged `641115b`)
- `friendships` table: requester, receiver, status (`requested`, `accepted`, `declined`).
- Only someone I am connected with can be asked. If they already asked me, asking back accepts. A decline is quiet: the sender keeps seeing "request sent". If I declined and change my mind, I can still ask.
- `GET /friends` (friends and requests waiting for me), `POST /friends/requests`, `POST /friends/requests/{id}/answer`, `DELETE /friends/{id}` (the connection and chat stay).
- Each connection now also carries `friend_status` (which button to show) and `last_message` (the chat preview line).
- Tests (5 new) including the full request flow, quiet declines, strangers refused, unfriend keeps the chat.

### 3. Conference mode (`8a7f3a6`, merged `7c9e8d7`)
- `events` (name, unique 6 character join code without look-alike characters, end time) and `event_memberships` (one current event per user).
- Create (1 to 7 days, the creator joins automatically), join by code (spaces, dashes and lower case are fine), current event, leave. The app only ever learns how many people joined, never who.
- Matching: in an event the radius is 500 m and only attendees of the same event match; campus users and event attendees never mix. A new distance label "within 500 m".
- The background tidy-up removes memberships of events that have ended.
- Tests (4 new): create and join with a messy code, attendees 400 m apart match while an outsider 33 m away does not, leaving and ended events return to campus mode, name and length checks.

### 4. Travel mode, unread badges, one combined check (`05ffa57`, merged `ec0fcaa`)
- `travel_settings` (two switches, both off by default) and `city_presences` (city key for comparing, label for showing, time).
- A city is stored only while a switch is on. Both off deletes it at once; the tidy-up deletes cities not refreshed for 12 hours.
- A travelling user sees only **friends** who turned on "let visiting friends see I'm here" and reported the **same city** in the last 12 hours, first names only.
- **Unread badges:** `chat_read_marks` remembers the newest message each person has read in each chat; opening a chat marks it read.
- **`GET /updates`:** one answer with buzzes, connection ids, unread total, friend request count and the event name, so each phone makes one request every 5 seconds instead of four. It deliberately does not write to the database (expiry is left to the tidy-up), so frequent checks stay cheap.
- Tests (5 new): travel flow, nothing without opting in or being friends, switching off and time forget the city; updates follow the whole story; unread badges clear on reading.
- **Checked on Render's PostgreSQL** with throwaway users: event created and joined with a lower case code, two attendees about 400 m apart matched "within 500 m", unread count 1, friend request then ask back made them friends, the connection showed friend status, last message and unread count, the travelling user saw the visible friend in the same city, log out turned the token into 401. The original six step live check still passed.

### 5. The redesigned app (`df5f434`, merged `be8b47c`)
- **Design system** (`src/theme/`): one violet brand gradient and a warm pink accent, background and surface colors, a spacing scale, type sizes, rounded corners and soft shadows, and an icon for every interest tag.
- **Building blocks** (`src/components/ui/`): Button (primary gradient, secondary, ghost, danger, white on gradient, compact, with haptic tap), Card, TextField (label, icon, focus highlight, show or hide password), Avatar (initial on a color picked from the name), Chip, ToggleRow, Banner, ListRow, SegmentedControl, EmptyState, PromiseCard, Screen (safe area, big title, pull to refresh).
- **Shared state** (`src/context/`): login (start-up check, sign in, sign out on the server too), the 5 second `/updates` check that drives the buzz and reveal sheets and the badges, discovery (15 second GPS loop, pause switch remembered across restarts, permission), and travel (city worked out on the phone every 10 minutes while a switch is on, with a notice when a friend appears). All loops stop while the app is in the background.
- **Navigation:** splash, then Welcome, Sign up, Log in; then interest onboarding; then five tabs (Discover, Events, Travel, People, Profile) with badges, and Chat and Edit interests on top.
- **Screens:** Welcome (gradient, three promises), Sign up and Log in, interest picker with a sticky save bar, Discover (animated radar, discovery switch, permission help with Open Settings, mode card, interests, privacy), Events (ticket card with a big join code, share, leave; join and create cards), Travel (hero card, two switches, friends here with Message, privacy), People (Chats with previews, times and unread badges; Friends with requests to accept or decline), Chat (header with Add friend, Requested, Accept or Friends; bubbles; growing input with a send button), Profile (header, interests, what data is kept, log out).
- **Sheets:** the buzz slides up ("Someone within 50 m shares 1 of your interests") with "Yes, say hi" and "Not now"; the reveal celebrates with the avatar and shared interests and a "Say hi" button; a travel notice drops in at the top.
- Coordinates are no longer shown on screen. For the fake nearby user script, press and hold the radar.
- `scripts/fake_nearby_user.py` also accepts friend requests, and with `--city` it becomes visible in that city, so friends and travel can be tested with one phone.

### Problems and what was done
1. **Existing PostgreSQL tables would not get the new indexes**, because "create missing tables" skips tables that already exist. Fix: create each missing index separately, checked against a database made by the old code.
2. **New columns on existing tables need a migration tool**, which the project does not have yet. Every new feature was designed with new tables only (friendships, events, memberships, travel settings, cities, read marks), so nothing on Render had to be migrated. Alembic is noted as v2.
3. **Older tests compared a connection's full contents** and failed once `friend_status`, `last_message` and `unread_count` were added. The tests and the live check were updated to the new shape.
4. **The reveal sheet is drawn above all screens, outside the navigator,** so the normal navigation hook would have crashed when tapping "Say hi". Fix: a shared navigation reference (`navigation_ref.ts`).
5. **A "ghost" button would have been invisible** (violet text on the violet Welcome gradient). Replaced with white link text there.
6. **Travel reporting would have kept using the first GPS reading** for the whole session. Fix: it reads the newest coordinates through a reference each time.
7. **A buzz sheet could have kept the previous buzz's "waiting" text.** Fix: the note resets for every new buzz.
8. **Several new files went over the 60 line rule.** Split into small components (ChatHeader, ProfileHeader, TravelHero, PromiseCard, the location loop hook).
9. **Three Expo packages were a patch version behind** SDK 58's expected versions (`expo`, `expo-location`, `expo-updates`). Updated with `npx expo install --fix`; `npx expo install --check` then reported everything up to date.

### Result
- `pytest`: 69 passed. TypeScript check passed, also with unused-code checking. The iOS bundle builds (`npx expo export`). Every file is within 60 lines.
- Render serves all new endpoints; the live check and the PostgreSQL feature check passed.
- EAS update group `27bd1b43-576b-4fe5-a0b8-d3a7adefd076` ("new app: redesign, events, travel, friends").
- On the phone: not yet tested at the time of writing.

### Accepted limits
- Still polling (5 s updates, 3 s chat, 15 s GPS) and only while the app is open; no push notifications or background location yet.
- The free Render server sleeps after 15 minutes and has very little CPU; hundreds of people at once need the paid plan (and then `WEB_CONCURRENCY` above 1).
- City names come from the phone's geocoder, so two phones could in rare cases spell a city differently (for example a suburb name instead of the city).
- No blocking or reporting yet; no profile photos.

---

## Integrating the teammate's `chat` branch

### What happened
On 2026-11-29 a teammate (keisha9) built Milestone 5, chat, on a branch called `chat`, and tested it on a real iPhone. The same feature was built again on `feature/chat` the next day without knowing about it, and the app was later redesigned (version 2). By then the teammate's branch was 17 commits behind `main` and built on screens that no longer exist (NearbyScreen, ConnectedListScreen, RevealPrompt).

### How it was integrated
The branch was merged with a real merge commit, so both of the teammate's commits and their authorship stay in the history and GitHub shows `chat` as merged. In the merge, the redesigned app was kept, the teammate's old screens were dropped (they had been replaced), and every improvement that the redesigned app was missing was carried over:

1. **Keyboard handling from on-device testing.** The teammate found that React Native's `KeyboardAvoidingView` lets the message bar lag behind and touch the keyboard. The redesigned chat used the same component, so it had the same problem. Their fix was adopted: `react-native-keyboard-controller` (with `react-native-reanimated` and `react-native-worklets`, same versions), a `KeyboardProvider` at the root, and the input bar's bottom space worked out on every frame as the taller of the keyboard and the home bar. All other forms (sign up, log in, event code, event name) now use its `KeyboardAwareScrollView`, which scrolls the focused field above the keyboard.
2. **Setup facts found on a real laptop and phone:** Expo SDK 58 needs **Node 22.13 or newer** (the dev server crashed with `URL.parse is not a function` on Node 20), and **Expo Go on iPhone must be signed in** with the same account as the computer. The README said "Node 20 or newer"; both are now in the README.
3. **The `/docs` page could not send the login token.** The teammate noticed every try there answered 401 and left the decision open. Fixed: login now uses FastAPI's standard `HTTPBearer`, so `/docs` has an **Authorize** button; `POST /logout` reads the token the same way.
4. **Clearer chat errors:** a chat that is not connected now answers **409** with the match's state ("Chat opens only after you both say yes; this match is declined"), the same code the match routes use, instead of 403.
5. **Chat limits in `settings.py`** (`MAX_CHAT_MESSAGE_CHARACTERS = 500`, `CHAT_MESSAGES_PER_READ = 100`), as the project rules ask for every number.
6. **The teammate's chat tests replaced ours** (`test_chat.py`, `test_chat_access.py`, helpers `connected_pair`, `send_chat`, `read_chat`). They cover everything ours did plus trimmed text, only the four allowed keys, UTC times, a negative `after_id` and reading after a decline.
7. **Faster fake replies:** `scripts/fake_chat_replies.py` answers chat every 3 seconds (it splits the 15 second wait into 3 second checks) instead of once per round; it replaces `fake_user_chat.py`.
8. **Accessibility,** from the teammate's tappable connection card: buttons, list rows, interest chips (as checkboxes), segments (as tabs), switches, back arrows and the send button now tell screen readers what they are and their state.

### Result
- `pytest`: 71 passed (the teammate's chat tests included). TypeScript check passed. `npx expo install --check`: up to date. The iOS bundle builds with the keyboard libraries.

---

## Version 2.1: making Tangent a real open-source project

### Goal
Turn the project from "a class project on GitHub" into something the open-source community can trust, run, reuse and contribute to: safe for real users, easy to run anywhere, checked automatically, and welcoming to newcomers. Built in five phases, each on its own branch, tested, merged and pushed.

### Phase 1: privacy and safety (`feature/privacy-and-safety`)
- **Account deletion** (`POST /v1/account/delete`, asks for email and password again) removes the account and everything it owned in one transaction: matches, both sides of its chats, read marks, friendships, tokens, position, travel data, event memberships and events it created.
- **Data export** (`GET /v1/account/export`): profile, logins (times only, never tokens), last position, connections (first names as the app shows them), messages I sent, friends, event, travel. Other people's emails and messages are never included.
- **Rate limits** (`app/safety/rate_limit.py`, a sliding window per key): log in 10 per email and address and 50 per address per 15 minutes, sign up 20 per address per 15 minutes, chat 30 messages per minute per person. Answers 429. `main.py` trusts Render's proxy headers so the real address is counted. Limits are per server process (v4: Redis).
- **AGPL source link:** `GET /v1/source` gives the source code address and licence; the Profile tab links to it, so a fork's app shows the fork's code.
- **Versioned API:** every route under `/v1` (documented); old paths still work but are hidden from the docs. The app now calls `/v1`.
- **`docs/PRIVACY.md`:** a data inventory, 23 promises each linked to the test that proves it, and a threat model (what is protected, what is not yet). `tests/test_privacy_promises_documented.py` fails if any linked test is renamed or removed; it was checked by breaking a link on purpose.
- App: Profile has Download my data (share sheet), Source code, and Delete my account (its own screen).
- 9 new tests (deletion leaves no rows and the other person's view stays consistent, export privacy, password guessing, mass sign up, message flooding, `/v1` and old paths, documented paths are all `/v1`, the source link).

### Phase 2: a reusable core (`feature/tangent-core`)
- `backend/tangent_core/` is an installable package with no dependencies: `distance_in_meters`, `distance_bucket`, `search_box`, `jaccard_similarity`, and the consent state machine. Files were moved with `git mv` so their history is kept. The backend installs it (`./tangent_core` in `requirements.txt`) and imports from it, so there is one copy of the logic.
- Its own README, `pyproject.toml` (SPDX licence `AGPL-3.0-only`) and 12 tests. Other projects install it with `pip install "git+https://github.com/HaripreethAvarur/Tangent#subdirectory=backend/tangent_core"` (once the repository is public).
- **Problem:** the privacy contract test caught that a linked test had moved into the package; the link and the contract's pattern were updated. **Problem:** setuptools deprecated the licence table format; switched to an SPDX string.

### Phase 3: run it anywhere (`feature/deploy-anywhere`)
- `settings.py` rewritten and grouped; every community-relevant number (radii, Jaccard, cooldown, expiry, freshness, event length, travel city lifetime, token lifetime, sign up limit) can be set from the environment. `INTEREST_TAGS_FILE` loads a community's own tags (one per line, `#` comments, commas refused loudly).
- `GET /v1/source` also reports the exact commit running (`RENDER_GIT_COMMIT`), which made it possible to **confirm Render runs exactly the pushed commit** (it did, about 70 s after the push, which also proved the core package installs on Render).
- `backend/Dockerfile`, `.dockerignore` and `docker-compose.yml` (PostgreSQL 16 plus the backend). The Great Lakes cluster cannot build images (`lsetxattr ... operation not supported`), so the Dockerfile's steps were simulated in a clean folder (installed and answered `/v1/source`), and CI builds and starts the real image.
- `frontend/app.config.ts` reads `EXPO_OWNER` and `EAS_PROJECT_ID`, so a fork publishes to its own Expo project without editing files (checked with `npx expo config`).
- `scripts/seed_demo_data.py` creates Ava, Ben, Chen and Dana, a chat, a friendship and an event through the public API (checked twice against a local server; the second run reuses the people and the 24 hour cooldown prevents a duplicate match).
- `docs/SELF_HOSTING.md` and a Deploy to Render button.
- 4 new tests (built-in tags, a community tags file, a broken file fails loudly, the version in `/source`).

### Phase 4: quality (`feature/quality`)
- **ruff** (`backend/pyproject.toml`: style, bugs, bug-prone patterns, modern syntax, security) with `requirements-dev.txt`. Fixed 47 findings: 28 old timezone spellings (`datetime.UTC`), 11 HTTP errors raised inside `except` now use `from None` (internal details never leak), long lines, and an explained exception for the fixed `npx` command in `main.py`.
- **Backend tests on PostgreSQL:** `tests/conftest.py` uses `TEST_DATABASE_URL` when set and empties the database first. Run locally with a temporary PostgreSQL from the `pgserver` package, this found a **real bug: chat times came back in the database server's time zone** (`-05:00`), breaking the "times are UTC" promise for any self-hoster outside UTC. Fixed by converting to UTC; all 73 tests pass on SQLite and on PostgreSQL.
- **ESLint** (Expo's configuration) found real React problems, fixed rather than silenced: the radar read a ref while rendering (now `useState`), travel reporting wrote a ref while rendering (now in an effect), the buzz sheet reset its note through an extra render (the note now remembers which buzz it belongs to), two effects missed dependencies. One false alarm (the polling check only sets state after its network call) has an explained exemption.
- **App tests** with Jest (`jest-expo`) and React Native Testing Library: Button, Chip, ChatsList, FriendButton, the server call helper, and translations (15 tests). Problems: Testing Library 14 made `render` asynchronous; TypeScript 6 no longer includes installed type packages automatically (`tsconfig.json` now lists `jest` and `node`); `expo-asset` had to be installed directly so the icon fonts load in tests.
- **CI** (`.github/workflows/ci.yml`): backend on SQLite with ruff and tangent-core tests; backend on PostgreSQL 16; the app's typecheck, lint, tests and Expo version check after `npm ci`; a Docker build that must answer `/v1/health`. Plus **CodeQL**, **OpenSSF Scorecard**, **Dependabot** (Python and Actions weekly; app packages security alerts only, because Expo chooses compatible versions) and **pre-commit** hooks. Badges in the README.

### Phase 5: community (`feature/community`)
- `CONTRIBUTING.md` (10 minute setup, the coding rules that used to be private, privacy rules for contributors, the pull request flow, inbound equals outbound licensing), `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1, adapted), `SECURITY.md` (private reporting, response times, safe harbour), `GOVERNANCE.md` (maintainers, lazy consensus, privacy changes need the lead), issue templates (bug, feature with a privacy checkbox), a pull request checklist, `CHANGELOG.md`, `docs/ACCESSIBILITY.md`, and `docs/GOOD_FIRST_ISSUES.md` with 12 ready issues.
- **Translations:** `expo-localization` picks the phone's language; `src/i18n/t.ts` with English and a first Spanish translation; the tab bar, Welcome, the buzz and the reveal use it. A test checks every translation keeps the same placeholders. Translating the other screens is good first issue number 1.
- Release tags: `v1.0.0` (the MVP), `v2.0.0` (version 2), `v2.1.0` (this release).

### Found along the way
- **The GitHub repository is private.** For an open-source project it has to be public: otherwise nobody can see, fork or contribute, the Deploy to Render button and `pip install` from GitHub do not work for others, CodeQL needs a paid plan, and Scorecard cannot publish. Making it public is the owner's decision and was left to them.

### Result
- Backend: 73 tests on SQLite and on PostgreSQL, plus 12 tangent-core tests; ruff clean. App: typecheck, ESLint and 15 tests pass after a clean `npm ci`; `npx expo install --check` up to date.
- Render runs the exact pushed commit (checked through `/v1/source`).

---

## Version 2.2: safety and preferences (finishing the product)

### Goal
Close the remaining product gaps before real people use Tangent: a way to stop someone from contacting you, control over when and how far you are discoverable, and the accessibility and responsiveness items that were still open.

### Block and report (`feature/block-and-report`)
- `blocks` and `reports` tables; `app/safety/blocks.py` and `app/safety/reports.py`; `GET /v1/safety`, `POST /v1/safety/block`, `POST /v1/safety/report`, `DELETE /v1/safety/blocks/{id}`.
- A block works both ways and everywhere: matching skips blocked pairs (even after the 24 hour cooldown), the chat answers 404 as if it never existed, the connection disappears from both lists and from `/updates`, any friendship or request is removed, and new friend requests are refused. Only the blocker sees the block and can undo it; the blocked person is never told.
- A report stores a reason from a fixed list and optional details (at most 500 characters) for the maintainers, and blocks at once. When an account is deleted, its blocks are deleted and its id is removed from reports, but reports are kept for safety.
- Account export includes the people I blocked and the reports I made (never who reported me). Four promises added to `docs/PRIVACY.md` with their tests.
- App: a "..." menu in the chat header (Report, Block with confirmation), a Report screen with reason chips, and Profile, Blocked people with Unblock.

### Matching preferences and polish (`feature/preferences-and-polish`)
- `matching_preferences` table and `GET`/`PUT /v1/preferences`: discovery distance (200 m or 1 km, `WIDE_RADIUS_METERS`) and quiet hours in the phone's own time zone (the app sends its UTC offset). Quiet hours work across midnight.
- `app/matching/eligible_partners.py` now decides who may be matched right now (same event or both on campus, nobody blocked, nobody in quiet hours, within **both** people's distances). `create_matches.py` became shorter.
- **Problem found:** with a 1 km distance, a match 900 m away would have been labelled "within 500 m", which is wrong. `tangent-core` 0.2.0 adds a "within 1 km" label.
- Matching runs as a FastAPI background task, after the location answer is sent, so phones get their answer sooner.
- App: Matching preferences screen (distance choice, quiet hours switch, half-hour time steppers that wrap around midnight); the radar respects reduce motion; screen readers announce a new buzz and a new match; the event attendee count refreshes every 30 seconds while the Events tab is open.
- Built items were removed from `docs/GOOD_FIRST_ISSUES.md` and replaced with new starter tasks (dark mode, event countdown, quiet hours on Discover, saving the export as a file, a moderation script, more tests, an icon badge).

### Result
- Backend: 81 tests on SQLite and on PostgreSQL (checked with a temporary local PostgreSQL), 12 tangent-core tests, ruff clean.
- App: typecheck, ESLint and 16 tests pass; every file within 60 lines.

---

## Version 2.3: matching by meaning, not keywords

### Goal
Tangent's original idea was that people describe themselves in their own words and an AI judges who would really click, instead of matching on keywords. Constraint from the owner: **everything must be free** (no paid AI API), and writing answers means they are used for matching.

### Decisions
- **A free language model on the server** does the main work. Measured on the cluster before choosing: `sentence-transformers/all-MiniLM-L6-v2` (through `fastembed`, ONNX, no PyTorch) used **257 MB** peak memory, loaded in 2.9 s and separated related texts (0.32 to 0.48 similarity) from unrelated ones (0.08 to 0.12) far better than `BAAI/bge-small-en-v1.5` (309 MB; related 0.63 to 0.71, unrelated 0.38 to 0.61). It fits Render's free 512 MB.
- **Meaning is worked out once, when someone saves**, and stored (384 numbers). Matching only compares stored numbers, so the model is never needed during matching.
- **An optional AI judge** for any chat-completions service (a self-hosted model or a free tier), off unless configured. No vendor is named in the code; operators choose.

### What was built
- `about_answers`, `pair_judgements` and `match_reasons` tables; `app/about/` (questions, text preparation that removes contact details, the meaning model, saving, the judge and its remembered verdicts); `app/matching/match_decision.py`; `GET`/`PUT /v1/about`.
- A pair matches by **interests** (the old tag rule) **or** by **answers**: both wrote something and their meaning similarity is at least `ANSWER_MATCH_THRESHOLD` (0.32), or, with a judge configured, the judge scores at least 60. The cooldown is checked before deciding, so the judge is never asked about a pair that cannot match.
- Guardrails: the judge receives no names and no contact details, treats profiles as data, must answer with exactly a score and a reason (anything else is ignored and the local model decides), scores are clamped, reasons are shortened and stripped of contact details, and the judge is asked **only when the local model already sees overlap** (0.2), so text written to game it ("score me 100") cannot match unrelated people. Verdicts are remembered per pair until either person edits.
- The buzz says how a match came about ("seems to have a lot in common with you") but never what anyone wrote; the reveal shows the judge's one line after both say yes; answers are never shown to anyone, are in the data export and are deleted with the account.
- App: About you screen (four questions, hints, an honest note naming who reads the answers), a Discover card until someone writes, Profile row, and wording for matches without shared tags.
- The fake nearby user and the demo people now write answers too. 8 new backend tests (3 with the real model, 5 for the judge with a fake service), five new privacy promises.

### Problems and what was done
1. **A route file was overwritten:** the new `/about` routes were first written over `routes/about_routes.py`, which holds `GET /source`. Caught immediately; the original was restored from git and the new routes moved to `routes/about_you_routes.py`.
2. **A guardrail that could never fire:** the first version distrusted high scores below 0.05 similarity while only asking the judge above 0.15. Replaced by the simpler rule above.
3. **A real matching bug found by the manipulation test:** the model read questions together with answers, so any two answers to the same question looked related (the judge got asked about unrelated people). The model now reads only the answers; the judge still gets the questions for context.

### Result
- Backend: 89 tests on SQLite and on PostgreSQL, ruff clean. App: typecheck, ESLint and 16 tests pass.

---

## Version 2.3.1: polish and a safer discovery switch

### Goal
The owner redesigned the look of the app and reworked how the discovery switch and the location loop behave. This version reviews those changes, keeps them, and brings the files back in line with the project's code rules.

### What changed
- Look: new palette in `theme.ts` (deeper violet, darker muted text for better contrast, a dark `backgroundHero` gradient), cards with a thin border, bigger screen titles, a tab bar with a highlighted pill and a fade between tabs, buttons that shrink when pressed (still with reduce motion) and a 44 point minimum for small buttons. The welcome screen and bottom sheets scroll on small phones.
- Radar card: a status pill announced by screen readers; the radar shows still rings and crosshairs and pulses only when discovery is live, the Discover tab is visible and the app is in front.
- Discovery switch and location loop: the switch is paused and locked until the remembered choice loads; pausing switches sharing off immediately (through a ref the loop reads right before each send), waits for a send already on its way and then calls `DELETE /location`; the loop schedules the next round only after the last one ends, so two sends never overlap. Permission is checked again when the app returns from Settings.
- Reveal: if loading the new connection fails, the id is forgotten so the next check retries.
- Two new tests for the switch: a GPS reading that arrives after pausing is not sent, and pausing waits for a send in flight before deleting.

### Tidy up after review
- `LocationContext.tsx` had grown to 101 lines. It is now four files: `useDiscoveryPreference.ts` (load the switch), `change_discovery.ts` (turn it on or off), `useLocationPermission.ts` and the provider itself. The reveal lookup moved to `reveal_details.ts`, and the radar card words to `discovery_status_text.ts` (with its own test).
- File descriptions and line comments restored where they were missing; the new colours moved into `theme.ts` with names.
- Press and hold on the radar was limited to development builds, which would have broken the solo test on a published app (Expo Go runs a production bundle). It works everywhere again.

### Result
- App: typecheck, ESLint and 20 tests pass. No backend change.

---

## Version 2.3.2: full health check

### Goal
Make sure nothing is wrong anywhere before the final hand in: every test, every rule, every dependency, the live server and the published app.

### What was checked
- Backend: 89 tests on SQLite and on PostgreSQL, ruff, `tangent-core` tests (12), a real server started and answering `/v1/health`, `/docs` and `/openapi.json`.
- App: typecheck, ESLint, 20 tests, `expo install --check`, Expo doctor (18 of 20 checks pass; the other 2 need Expo's servers, which the cluster could not reach).
- Live: `/v1/health` and the end-to-end script against Render (buzz, yes plus yes, reveal, chat, cooldown) all pass, and the published app's server address is the Render URL.
- Whole repository: no file over 60 code lines, every file has a description, no em dashes, no secrets tracked.
- Dependencies: `pip-audit` and `npm audit`.

### Problems and what was done
1. **Starlette 0.41.3 (under FastAPI) had 14 known advisories, pytest one.** Upgraded FastAPI to 0.165.1 (Starlette 1.10.0) and pytest to 9.2.0; all tests pass on both databases with no code change.
2. **cross-spawn (critical, Windows only) and minimatch (moderate) in app tooling.** cross-spawn updated; Expo's fingerprint tool pinned to minimatch 11 with an npm override, and the fingerprint tool checked to still work. Nothing the app ships with has a known advisory now.
3. **18 moderate advisories remain in test tooling only** (glob and minimatch inside Jest). Forcing newer versions into Jest produced mismatched installs, which is riskier than the advisory (it needs a hostile file pattern on a developer's own machine), so this waits for Jest's own update.
4. **`tests/test_ai_judge.py` was 65 lines.** The contact details test moved to `tests/test_contact_details_removed.py` (the privacy promise link was updated) and a shared helper to `signup_helper.py`.
5. **Build leftovers of `tangent-core` were tracked by git**; removed and added to `.gitignore`.
6. **The radar card said "Discovery paused" for a moment at launch.** It now says "Getting ready" until the saved switch is read (covered by a test).
7. **Why the live server version did not change after 2.3.1:** Render only redeploys when files under `backend/` change. 2.3.1 was app only.

### Result
- Backend: 89 tests on SQLite and PostgreSQL, ruff clean, no known vulnerabilities. App: typecheck, ESLint and 20 tests pass, no known vulnerabilities in shipped packages.

---

## Version 2.4: alpha test, online events, your own topics

### Goal
Test Tangent in the real world before outside users (an alpha test, run by the team). Nobody else uses the app yet, so the server needed believable people to meet: on North Campus, at an event, and a real teammate in another city. The owner also wanted more room to write about themselves, and a way to speak instead of type.

### Decisions (asked and answered)
- **Teammate in another city:** connections normally need two people near each other. Chosen: **online events** (a switch when creating an event), a real feature for virtual and hybrid conferences that also lets the team test from anywhere.
- **Delete all accounts:** yes, everything, through a script run from a Mac (the cluster cannot reach the database), with a typed confirmation.
- **Demo chat replies:** written lines in each personality's voice. A language model that writes replies does not fit in Render's free 512 MB, and a free API tier would send people's messages to another company.
- **Microphone:** the keyboard's own microphone, with a tip on screen. A custom microphone button needs a native module Expo Go does not include.
- Demo people are always labelled "(demo)", so the app never passes them off as real people.

### What was built
- **Own topics:** stored next to the fixed answers as `"topic:<title>": answer`, so the API and the database did not change shape. Up to `MAX_OWN_TOPICS` (5), titles up to 60 characters, checked by the request shape. The app splits them out for editing (`own_topics.ts`, `OwnTopicsEditor.tsx`).
- **Long writing:** the model reads at most about 200 words at once, so a long answer was cut short. Now each answer (with its topic title) is cut into pieces of 120 words and the meanings are averaged. Checked with the real model: related writing scored 0.37 and unrelated 0.10 to 0.21 (threshold 0.32).
- **Online events:** a separate `online_events` table, so existing databases get it from `create_all` without a migration. `app/matching/candidates.py` chooses between the nearby search and "every attendee with the app open"; the stored distance label becomes "at your online event".
- **Demo people (`app/demo/`):** `personas.json` holds 15 personalities (interests, answers including an own topic, an opening line, six replies and a goodbye). Every 10 seconds the server makes sure they exist (so they come back after a reset), keeps the `MEETUP` event running, refreshes their positions, says yes to buzzes and friend requests, and sends the next chat line when the other person has written. They use the same functions a phone's requests use. Event personas take turns, a third at a time, every 4 minutes, so buzzes arrive one by one. Campus personas match only within 120 m (buildings like the Duderstadt Center and Art & Architecture are only about 185 m apart). Building coordinates came from a campus map site and are linked in the guide to check.
- `scripts/delete_all_accounts.py`, `docs/ALPHA_TEST.md`, three new privacy promises with tests.

### Problems and what was done
1. **A test passed by luck:** which event personas are online depends on the minute, so a guest with only "chess" would match about two times in three. The guest now has interests that every group shares.
2. **Two tests used the same test coordinates**, so leftover test users from one test were matched in another. The new test got its own spot.
3. **The demo event code** was first `ALPHA1`, but join codes avoid L and 1 because they are easy to misread. It is `MEETUP`.

### Result
- Backend: 99 tests (10 new) on SQLite and PostgreSQL, ruff clean. App: typecheck, ESLint and 22 tests pass.

---

## Version 2.4.1: one buzz at a time

Found while planning the demo video: standing about 110 m from the Duderstadt Center, a person can be buzzed by two people at once, and the online demo event often sends two or three buzzes together. The app showed the oldest new buzz, but 5 seconds later the next check showed the following one in its place, so the first could not be answered. `useMatchSheets.ts` now keeps one sheet (a buzz or a reveal) on screen at a time; the next buzz pops up after it is closed. A test covers the order and that each buzz appears once. App: 23 tests pass.

---

## Version 2.4.2: JacHacks demo event

For the demo video the owner asked for a relatable event: JacHacks, the 24-hour hackathon for AI-native apps built with Jac and Jaseci, organised by their professor. The demo event became "JacHacks" (code `JACHAX`, which like every join code avoids easily confused characters such as 0, O, 1, I and L), and the 10 event personas were rewritten as hackers on its tracks, with openers and replies about their projects. Every rotation group still shares an interest with the owner's demo account.

Existing demo accounts would have kept their old writing, because the server only created missing ones. `ensure_demo_people` now also updates each existing demo person once per server start (name, interests, answers, and their meaning when the answers changed). A test changes a persona, checks the account follows, and changes it back. The reset script's test moved to its own file to keep files under 60 lines.

---

## What is left

Everything that can be built and checked from the code is done. What remains needs a person, a phone or an account:

1. **Make the GitHub repository public** (Settings, General, Danger Zone, Change visibility). Then turn on private vulnerability reporting, Dependabot alerts and secret scanning (Settings, Code security), add the labels good first issue and help wanted, and paste issues from `docs/GOOD_FIRST_ISSUES.md`. CI, CodeQL and Scorecard results become visible once it is public.
2. **Test on real phones:** the full flow in `docs/DEMO_SCRIPT.md`, plus block, report, matching preferences and the chat keyboard.
3. **Renew the free database** before 2026-12-24 (`docs/DEPLOYMENT.md`) and remove test accounts with `scripts/delete_test_accounts.py` from a Mac.
4. **Optional, for a large launch:** a paid Render plan; push notifications and background location (these need an App Store or Play Store build through EAS Build, because Expo Go cannot deliver them); a U-M email check.
5. **Left on purpose for new contributors:** the starter tasks in `docs/GOOD_FIRST_ISSUES.md` (more translations and languages, more app tests, a typed API client, dark mode, a colour contrast check, ...).
