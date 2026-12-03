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
| `ANSWER_MATCH_THRESHOLD` | 0.32 | How similar two people's writing must be (0 to 1) to match without an AI judge |
| `LANGUAGE_MODEL_NAME` | sentence-transformers/all-MiniLM-L6-v2 | The free local model that reads answers (about 90 MB, downloaded on first use, about 250 MB of memory) |
| `AI_JUDGE_BASE_URL`, `AI_JUDGE_API_KEY`, `AI_JUDGE_MODEL` | empty (off) | Optional AI judge: any service that speaks the chat-completions format, including free tiers and self-hosted models (for example Ollama). All three must be set |
| `AI_JUDGE_NAME` | "an AI service" | The name people see on the About you screen, so they know who else reads their answers |
| `AI_JUDGE_MATCH_SCORE` | 60 | The judge's score (0 to 100) needed for a match |
| `MAX_OWN_TOPICS` | 5 | How many topics of their own people can add on the About you screen |
| `DEMO_PEOPLE_ENABLED` | false | `true` runs 15 labelled demo people for alpha testing (see [ALPHA_TEST.md](ALPHA_TEST.md)). The Render blueprint switches it on; set it to `false` for a server real people use |
| `DEMO_EVENT_CODE`, `DEMO_EVENT_NAME`, `DEMO_NAME_SUFFIX` | `JACHAX`, JacHacks, " (demo)" | The demo event's join code and name, and what follows every demo person's first name |
| `SOURCE_CODE_URL` | this repository | **Required for forks under the AGPL:** the link to *your* source code, shown in the app's Profile tab and at `/v1/source` |
| `WEB_CONCURRENCY` | 1 | More server processes on a bigger plan |

## Matching by what people write

Works out of the box and costs nothing: a small language model runs inside the server, turns each person's answers into numbers that capture their meaning, and matching compares those numbers. Answers never leave your server.

Optionally, add an **AI judge** for sharper matches and a "why you might click" line. Set the three `AI_JUDGE_*` variables to any service that speaks the common chat-completions format: a model you host yourself (for example Ollama, fully private) or a provider's free tier. The judge only receives the answers of two nearby people, without names or contact details, and only when the local model already sees some overlap. **Before using a free tier, read the provider's terms:** some use what they receive to train their models. Tell your community, and set `AI_JUDGE_NAME` so the app names the provider honestly.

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
