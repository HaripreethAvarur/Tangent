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

## Next: Milestone 2, signup, login and interest tags (planned, not started)

The plan as of now:

- **Backend**
  - `users` table (id, unique email, first name, password hash, interest tags as comma separated text, created at) and `login_tokens` table (random token, user id, created at).
  - `login/` folder: password hashing with `hashlib.pbkdf2_hmac` from the standard library, random tokens from `secrets.token_urlsafe(32)`, and a `current_user` FastAPI dependency that reads `Authorization: Bearer <token>`.
  - New endpoints: `POST /signup`, `POST /login`, `GET /interest-tags` (the fixed list of 20 tags), `GET /profile`, `PUT /profile`.
  - `POST /location` uses the logged-in user instead of a `user_id` in the body. The temporary random id goes away.
  - Tests: signup works, duplicate email rejected, wrong password rejected, endpoints reject a missing token.
- **Phone app**
  - Signup, Login, Interest Picker and Nearby screens, switched with a simple `currentScreen` state (no navigation library).
  - The login token is saved with `expo-secure-store`, so you stay logged in after restarting the app.
- **Done when:** you can sign up on the phone, pick tags, close and reopen the app and still be logged in, and the database shows your position under your real user id.
