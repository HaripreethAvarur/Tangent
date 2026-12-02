# Contributing to Tangent

Thank you for wanting to help! Tangent is a small, friendly codebase on purpose: every file is short, does one job, and explains itself, so a first-time contributor can understand a whole feature in an afternoon. Contributions of every size are welcome: code, tests, translations, accessibility checks, docs, design, and bug reports.

## Find something to work on

- Issues labelled **good first issue** are small and well described. [docs/GOOD_FIRST_ISSUES.md](docs/GOOD_FIRST_ISSUES.md) lists ready-made ones with the files to touch and what "done" means.
- Bigger ideas live in [docs/ROADMAP.md](docs/ROADMAP.md). For anything that changes behaviour, open an issue first (use the feature template) so we can agree on the approach before you write code.
- Found a security or privacy problem? Do **not** open an issue; see [SECURITY.md](SECURITY.md).

## Set up (about 10 minutes)

You need Python 3.11+, Node.js 22.13+, and the Expo Go app on a phone.

```bash
git clone https://github.com/HaripreethAvarur/Tangent.git && cd Tangent

# Backend
cd backend
python3 -m venv ../.venv && source ../.venv/bin/activate
pip install -r requirements-dev.txt
pytest                                     # all tests pass before you start
python main.py                             # http://localhost:8000/docs
python scripts/seed_demo_data.py           # demo people, a chat and an event, in a second terminal

# Phone app
cd ../frontend
npm install
echo "EXPO_PUBLIC_API_URL=http://<your-laptop-ip>:8000" > .env
npx expo start                             # scan the QR code with Expo Go
```

Prefer PostgreSQL locally? `docker compose up --build` runs the backend on PostgreSQL. To test with one phone, `python scripts/fake_nearby_user.py` creates a person next to you who says yes and chats back (see the README).

## How the code is written

These rules keep Tangent readable for newcomers. Reviews check them.

1. **Small files.** About 30 to 40 lines of code; never above 60. Split a growing file into a folder.
2. **One job per file**, named after that job (`jaccard_similarity.py`, never `utils.py` or `helpers.py`).
3. **Folders by feature** (`backend/app/friends/`, `frontend/src/screens/travel/`).
4. **Long, descriptive names:** `distance_in_meters`, not `d`.
5. **Comments explain each meaningful line** in plain English, and every file starts with a short description.
6. **Plain functions,** no clever abstractions (no custom base classes, decorators or metaclasses).
7. **Types everywhere:** type hints in Python, TypeScript types in the app.
8. **Routes stay thin:** they check input and call one feature function.
9. **Every number lives in `backend/app/settings.py`** and can be set from the environment.
10. **No em dashes** in text, comments or docs.

## Privacy rules for contributors

Tangent's promises are in [docs/PRIVACY.md](docs/PRIVACY.md), each backed by a test.

- **New data needs a row in PRIVACY.md**: what it is, why, how long it is kept, who can see it.
- **New promises need a test**, linked from PRIVACY.md. `test_privacy_promises_documented.py` fails if a linked test disappears.
- **Never send identifying data before a mutual yes**, never send exact locations to another user, and never log GPS positions.
- **Account deletion and export must keep working:** new tables that hold someone's data are added to `accounts/delete_account.py` and, where useful, `accounts/export_my_data.py`.

## Making a change

1. Fork the repository and create a branch: `feature/<short-name>` or `fix/<short-name>`.
2. Write the change **with tests**. Backend: `backend/tests/`. App: a `__tests__` folder next to the component.
3. Run the same checks as CI:
   ```bash
   cd backend && ruff check . && pytest && pytest tangent_core/tests
   cd frontend && npm run check            # typecheck, lint, tests
   ```
   Or install the hooks once: `pip install pre-commit && pre-commit install`.
4. Open a pull request using the template. Describe what changed and why, and add a screenshot for visible changes.
5. CI must pass (tests on SQLite and PostgreSQL, app checks, Docker build). A maintainer reviews within a week; small fixes are often merged the same day.

Commit messages are short and say what changed: `friends: show mutual friends count`, `fix: chat times in UTC on PostgreSQL`.

## Licence of contributions

Tangent is licensed under the GNU AGPL-3.0. By contributing you agree that your contribution is licensed under the same licence (inbound equals outbound). You keep the copyright to your work.

## Conduct

Everyone taking part follows our [Code of Conduct](CODE_OF_CONDUCT.md). Be kind, assume good intent, and help newcomers.
