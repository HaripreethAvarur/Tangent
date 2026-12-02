# Run Tangent for your own community

Tangent is built so a campus club, a conference, a coworking space or a whole city can run its own copy, with its own interests and rules, without changing code. This guide takes about 20 minutes.

## 1. Deploy the backend

**One click:** [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/HaripreethAvarur/Tangent)

This reads `render.yaml` and creates a web service plus a PostgreSQL database on your own Render account. The server creates all tables itself on first start. For a fork, change the repository link in that button to your fork.

**Anywhere with Docker:**

```bash
docker compose up --build        # PostgreSQL plus the backend on http://localhost:8000
```

**By hand:** any host that runs Python 3.11 can run `pip install -r requirements.txt && python main.py` inside `backend/`, with `DATABASE_URL` pointing at PostgreSQL.

Check it with `https://<your-server>/v1/health`, then run the end-to-end check:

```bash
cd backend && python scripts/check_live_server.py --server https://<your-server>
```

## 2. Make it yours (environment variables)

Set these on your host (Render: service, Environment). All are optional; the defaults are what the project is tested with.

| Variable | Default | Use it for |
|---|---|---|
| `INTEREST_TAGS_FILE` | built-in 20 tags | Your own interests: a text file with one tag per line (lines starting with `#` are comments, no commas). For example a robotics conference could list "Computer vision", "Motion planning", "Hardware". |
| `NEARBY_RADIUS_METERS` | 200 | A dense campus might use 100; a city meetup 1000 |
| `WIDE_RADIUS_METERS` | 1000 | The wider distance people can choose in Matching preferences (the other choice is `NEARBY_RADIUS_METERS`) |
| `EVENT_RADIUS_METERS` | 500 | The size of your venue |
| `MINIMUM_JACCARD_SIMILARITY` | 0.1 | Raise it for stricter matches |
| `PAIR_COOLDOWN_HOURS` | 24 | How often the same two people can be buzzed |
| `PENDING_MATCH_EXPIRES_SECONDS` | 120 | How long people have to both say yes |
| `LOCATION_FRESH_SECONDS` | 120 | How long a position counts (and is kept) |
| `EVENT_MAX_DAYS` | 7 | Longest event |
| `CITY_PRESENCE_FRESH_HOURS` | 12 | How long a travel city is kept |
| `LOGIN_TOKEN_LIFETIME_DAYS` | 60 | How long people stay logged in |
| `SIGNUPS_PER_ADDRESS` | 20 per 15 min | Raise it for a conference where everyone shares one Wi-Fi address |
| `SOURCE_CODE_URL` | this repository | **Required for forks under the AGPL:** the link to *your* source code, shown in the app's Profile tab and at `/v1/source` |
| `WEB_CONCURRENCY` | 1 | More server processes on a bigger plan |

## 3. Publish the phone app under your own Expo account

The app reads its Expo account and project from the environment (`frontend/app.config.ts`), so a fork does not need to edit any file.

```bash
cd frontend
npx eas-cli@latest login                      # your Expo account
npx eas-cli@latest init                       # creates your project and prints its id
export EXPO_OWNER=<your-account-or-team> EAS_PROJECT_ID=<the-id-it-printed>
npx eas-cli@latest env:create --name EXPO_PUBLIC_API_URL --value https://<your-server> \
    --environment development --environment preview --environment production --visibility plaintext
npx eas-cli@latest update --branch main --environment development --message "first release"
```

People open it in Expo Go from the QR code on your update's page (Preview). For an App Store or Play Store build, see Expo's EAS Build documentation.

## 4. Try it with demo data

```bash
cd backend && python scripts/seed_demo_data.py --server https://<your-server>
```

Creates Ava, Ben, Chen and Dana (`<name>.demo@example.com`, password `demo-password`): Ava and Ben are connected, have a short chat and are friends, and Dana runs a demo event whose code is printed. Remove all test and demo accounts later with `scripts/delete_test_accounts.py` (see `docs/DEPLOYMENT.md`).

## 5. Your responsibilities as an operator

- **Source code (AGPL-3.0):** if you change Tangent and run it for others, you must offer your changed source to them. Set `SOURCE_CODE_URL` to your public fork.
- **Privacy:** read `docs/PRIVACY.md`. As the operator you can see raw GPS for up to 2 minutes; tell your community, and never log or copy it.
- **Free hosting** sleeps after 15 minutes and is small. For hundreds of people at once use a paid plan and raise `WEB_CONCURRENCY`.
