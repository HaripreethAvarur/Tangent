# Deploying Tangent

The backend runs on Render (web service plus PostgreSQL, from `render.yaml`). The phone app is published to Expo's servers with EAS Update and opened in Expo Go. Nothing has to accept incoming connections on your own machine, so this works from a laptop or from the Great Lakes cluster.

## Backend on Render

### First time

1. Sign in at https://dashboard.render.com with GitHub.
2. Click **New** then **Blueprint**.
3. Pick the `Tangent` repository and click **Connect**. Blueprint name `tangent`, branch `main`, path empty.
4. Render lists two resources: `tangent-backend` (web service) and `tangent-db` (PostgreSQL). Click **Deploy Blueprint**.
5. Wait until `tangent-backend` shows **Live** (a few minutes the first time).
6. Copy the service URL from the service page, for example `https://tangent-backend-xxxx.onrender.com`. Render adds a suffix when the plain name is taken.
7. Open `<URL>/health`: it should show `{"status":"ok"}`.

The server creates all tables itself on start (`create_tables.py`), so a new empty database needs no setup.

### After that

- Every push to `main` redeploys automatically (about a minute).
- Logs are under the service's **Logs** tab.
- `python scripts/check_live_server.py --server <URL>` checks the whole flow end to end.

### Free plan limits

- The service sleeps after 15 minutes without requests. The first request after that takes up to a minute. Run the live check or open `/health` before a demo.
- The free PostgreSQL database is deleted 30 days after it was created. The current one shows **"Your database will expire on December 24, 2026"** on its page.

### Renewing the database before it expires

All accounts live in the database, so either way people sign up again afterwards (unless you upgrade).

- **Option A, keep everything:** on the `tangent-db` page click **Upgrade** and pick the smallest paid plan.
- **Option B, start a new free one (about 5 minutes):**
  1. A few days before the demo, delete `tangent-db` (database page, **Delete Database**).
  2. Open the Blueprint `tangent` and click **Manual sync**. Because `render.yaml` still lists `tangent-db`, Render creates a new one and connects it to `tangent-backend` through `DATABASE_URL`.
  3. If the backend does not redeploy by itself, open `tangent-backend` and click **Manual Deploy**, **Deploy latest commit**.
  4. Check with the live check script, then sign up again on the phones.
  5. If the sync does not create the database: create a new free PostgreSQL by hand, copy its **Internal Database URL**, and set it as `DATABASE_URL` under `tangent-backend`, **Environment**. Saving redeploys the service.

Doing Option B close to the demo gives the full 30 days around it.

## Phone app with EAS Update

One time:

```bash
cd frontend
npx eas-cli@latest login --device          # device code login, works on remote machines
npx eas-cli@latest env:create --name EXPO_PUBLIC_API_URL --value <backend URL> \
    --environment development --environment preview --environment production --visibility plaintext
```

After each app change:

```bash
npx eas-cli@latest update --branch main --environment development --message "what changed"
```

With `--environment`, EAS uses the variables stored on Expo's servers and ignores the local `frontend/.env`. If the server address ever changes, update the Expo variable (`eas env:update`), not only the local file.

On the phone: sign in to Expo Go with the same Expo account, open the update on expo.dev, click **Preview**, scan the QR code. Expo Go downloads a new update in the background on one launch and uses it on the next, so after publishing, opening through **Preview** is the reliable way to get the newest version immediately.

## Cleaning up test accounts

The fake nearby user and the live check create accounts ending in `@example.com`. To remove them and everything they own (matches, chat messages, tokens, positions):

```bash
cd backend
read -s "DATABASE_URL?DB URL: " && export DATABASE_URL && echo     # zsh (Mac); paste the External Database URL
python scripts/delete_test_accounts.py         # lists only
python scripts/delete_test_accounts.py --yes   # deletes
```

The Great Lakes cluster blocks outgoing database connections (port 5432), so run this on a personal computer that has the repo and `pip install sqlalchemy "psycopg[binary]"`. On bash use `read -s -p "DB URL: " DATABASE_URL` instead of the zsh line.
