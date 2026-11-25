# Tangent version 1 (MVP) specification

## What version 1 does, end to end

1. A user signs up in the phone app with email, password and first name, then picks interest tags from a fixed list.
2. While the app is open, the phone sends its GPS position to the server every 15 seconds.
3. Each time a position arrives, the server looks for other users who sent a position in the last 2 minutes, are within 200 m, and share at least one interest tag.
4. For each new pair, the server creates a **pending match**. A pair can only be matched once per 24 hours.
5. Each phone asks the server every 5 seconds "do I have a pending match?". When one appears, the phone vibrates and shows: "Someone within 100 m shares 2 of your interests. Want to say hi?" with Yes and No buttons. No name is shown.
6. If both say yes within 2 minutes, the match becomes **connected**. Both phones now show the other person's first name and the shared tags, and open a chat.
7. If either says no, or 2 minutes pass, the match becomes **declined** or **expired** and nothing is revealed.
8. Chat works by the phone asking for new messages every 3 seconds.

Known limits we accept in version 1 (each one is fixed in a later version, see `ROADMAP.md`): the app must be open on both phones (no background location, no push notifications), the server stores each user's latest GPS point for up to 2 minutes, and chat uses polling.

## Folder structure

```
tangent/
  README.md
  LICENSE
  .gitignore
  docs/
  backend/
    main.py                       # entry point: python main.py
    requirements.txt
    .env.example
    app/
      server.py                   # builds the FastAPI app and plugs in all routes
      settings.py                 # reads environment variables in one place
      database/
        connection.py             # engine and session from DATABASE_URL
        create_tables.py          # creates tables on startup
        tables/
          user_table.py
          login_token_table.py
          latest_location_table.py
          match_table.py
          chat_message_table.py
      login/
        password_hashing.py       # hashlib.pbkdf2_hmac, standard library only
        login_tokens.py           # create and look up random tokens
        current_user.py           # FastAPI dependency reading the Authorization header
      interests/
        interest_tag_list.py      # the fixed list of tags
      proximity/
        distance_in_meters.py     # haversine formula
        distance_bucket.py        # 137 m becomes "within 200 m"
        nearby_users.py           # fresh locations within 200 m
      matching/
        jaccard_similarity.py
        pair_cooldown.py          # was this pair matched in the last 24 h?
        create_matches.py         # runs after each location update
      consent/
        match_status.py           # the allowed states and moves between them
        answer_match.py
        expire_old_matches.py
      chat/
        send_message.py
        read_messages.py
      routes/                     # thin: each route only validates and calls a feature function
        health_routes.py
        signup_and_login_routes.py
        profile_routes.py
        location_routes.py
        match_routes.py
        chat_routes.py
      request_and_response_shapes/  # Pydantic models, one file per route file
    tests/
      test_jaccard_similarity.py
      test_distance_in_meters.py
      test_match_status.py
      test_full_flow.py           # two fake users: signup, nearby, match, both yes, chat
    scripts/
      fake_nearby_user.py         # creates a fake user beside you and says yes, for solo testing
  frontend/
    App.tsx                       # decides which screen to show
    app.json
    package.json
    src/
      settings/server_address.ts  # reads EXPO_PUBLIC_API_URL
      server_calls/               # one file per backend area, plain fetch
      saved_login/login_token_storage.ts   # expo-secure-store
      screens/
        SignupScreen.tsx
        LoginScreen.tsx
        InterestPickerScreen.tsx
        NearbyScreen.tsx          # "Looking for people near you", shows my coordinates in dev mode
        ConnectedListScreen.tsx
        ChatScreen.tsx
      components/
        InterestTagButton.tsx
        BuzzPrompt.tsx            # the Yes / No popup
        ChatBubble.tsx
      repeating_tasks/
        useSendLocationEvery15Seconds.ts
        useCheckForMatchesEvery5Seconds.ts
        useCheckForMessagesEvery3Seconds.ts
```

Screen switching in `App.tsx` is a simple `currentScreen` state variable. No navigation library in version 1.

## Database tables

| Table | Columns | Notes |
|---|---|---|
| users | id, email (unique), first_name, password_hash, interest_tags (comma separated text), created_at | |
| login_tokens | token (primary key), user_id, created_at | random token from `secrets.token_urlsafe(32)` |
| latest_locations | user_id (primary key), latitude, longitude, updated_at | one row per user, overwritten each time, rows older than 2 minutes deleted on every update |
| matches | id, first_user_id, second_user_id, shared_tags, distance_bucket, first_user_answer, second_user_answer, status, created_at | answers are `waiting`, `yes`, `no`; status is `pending`, `connected`, `declined`, `expired` |
| chat_messages | id, match_id, sender_user_id, text, created_at | only allowed when the match is `connected` |

Store `first_user_id` as the smaller user id of the pair so that each pair has one canonical order.

## API endpoints

All endpoints except health, signup and login need the header `Authorization: Bearer <token>`.

| Method and path | Body | Returns |
|---|---|---|
| GET /health | | `{"status": "ok"}` |
| POST /signup | email, password, first_name | token |
| POST /login | email, password | token |
| GET /interest-tags | | the fixed tag list |
| GET /profile | | my first_name, email, interest_tags |
| PUT /profile | first_name, interest_tags | updated profile |
| POST /location | latitude, longitude | `{"saved": true}`; also runs matching |
| GET /matches/pending | | my pending matches: id, distance_bucket, number_of_shared_tags (no name) |
| POST /matches/{id}/answer | answer: yes or no | the match status |
| GET /matches/connected | | connected matches: id, other_first_name, shared_tags |
| GET /chat/{match_id}/messages?after_id=0 | | messages newer than after_id |
| POST /chat/{match_id}/messages | text (max 500 characters) | the saved message |

## Matching rules (all numbers live in `settings.py`)

- Nearby radius: 200 m
- Location counts as fresh for: 120 seconds
- Minimum Jaccard similarity: 0.1, and at least 1 shared tag
- Pair cooldown: 24 hours
- Pending match expires after: 120 seconds
- Distance buckets shown to users: "within 50 m", "within 100 m", "within 200 m"

## Starting interest tags

AI and machine learning, startups, music, basketball, soccer, cricket, hiking, coffee, photography, gaming, cooking, reading, film, open source, robotics, chess, running, art, travel, volunteering.

## Hosting plan

- Backend on a free or cheap Python host (for example Render or Railway) with a managed PostgreSQL database. Start command is `python main.py`. `main.py` reads the `PORT` variable the host provides.
- `settings.py` must turn a `postgres://` URL into `postgresql+psycopg://`, since many hosts hand out the first form and SQLAlchemy needs the second.
- The phone app points at the hosted URL through `EXPO_PUBLIC_API_URL` in `frontend/.env`.
- For local testing, campus Wi-Fi may block a phone from reaching a laptop. If that happens, test against the hosted backend or a tunnel instead.

## Demo script (this is what "done" means for version 1)

1. Fresh start: `python main.py` on the hosted server, app open in Expo Go on two phones.
2. Phone A signs up as "Hari" with music and AI. Phone B signs up as "Sam" with music and chess.
3. Both phones stand within 200 m. Within about 20 seconds both vibrate and show "Someone within 50 m shares 1 of your interests".
4. Both tap Yes. Both see the other's first name and "music", and the chat opens.
5. They exchange a message.
6. Repeat with the same two users: no second buzz (24 hour cooldown).
7. Show the database: the `latest_locations` table is empty a couple of minutes after the phones close.

For solo testing, run `python scripts/fake_nearby_user.py --latitude <lat> --longitude <lon>` using the coordinates shown on the Nearby screen. It creates a fake user beside you who always says yes.
