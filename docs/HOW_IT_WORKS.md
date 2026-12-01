# How Tangent works

A walkthrough for someone who knows Python but is new to mobile apps and web servers. Every box in the diagrams is a real file in this repo.

## 1. The big picture

The phone app never talks to another phone. Every phone talks only to one web server, and the server keeps everything in one database. The phone asks the server questions on a timer ("here is where I am", "anyone for me?", "any new messages?"). This is called **polling**.

```mermaid
flowchart LR
    subgraph Phone["Phone (Expo Go)"]
        Loop15["every 15 s<br/>send my GPS"]
        Loop5["every 5 s<br/>any match? any connection?"]
        Loop3["every 3 s<br/>new chat messages?"]
    end
    subgraph Server["FastAPI server on Render"]
        Routes["routes/ (thin)"]
        Features["proximity/ matching/<br/>consent/ chat/"]
        Cleanup["cleanup/ every 30 s"]
    end
    Database[("PostgreSQL<br/>users, login_tokens,<br/>latest_locations,<br/>matches, chat_messages")]
    Loop15 --> Routes
    Loop5 --> Routes
    Loop3 --> Routes
    Routes --> Features --> Database
    Cleanup --> Database
```

**Why polling and not instant push?** It is the simplest thing that works with Expo Go and needs no extra services. The roadmap replaces it with push notifications and WebSockets in version 4.

## 2. One location update, file by file

This is the heart of the app: a position arrives, and the server decides whether anyone should be buzzed.

```mermaid
sequenceDiagram
    participant Phone as useSendLocationEvery15Seconds.ts
    participant Route as routes/location_routes.py
    participant Login as login/current_user.py
    participant Save as locations/save_latest_location.py
    participant Old as locations/delete_old_locations.py
    participant Match as matching/create_matches.py
    participant DB as PostgreSQL

    Phone->>Route: POST /location {latitude, longitude}<br/>Authorization: Bearer token
    Route->>Login: who owns this token?
    Login->>DB: SELECT user_id FROM login_tokens
    Login-->>Route: user 2 (or 401 if unknown)
    Route->>Save: save user 2 at this position
    Save->>DB: DELETE old row, INSERT new row
    Route->>Old: forget positions older than 2 minutes
    Old->>DB: DELETE FROM latest_locations WHERE updated_at < now - 120 s
    Route->>Match: anyone near user 2?
    Match->>DB: fresh positions, both users' tags, recent matches
    Match->>DB: INSERT pending match (if all rules pass)
    Route-->>Phone: {"saved": true}
```

The matching rules inside `create_matches.py`, in order:

1. **Fresh:** the other person sent a position in the last 120 seconds (`proximity/nearby_users.py`).
2. **Near:** the haversine distance is at most 200 m (`proximity/distance_in_meters.py`).
3. **Shared interest:** at least one tag in common, and Jaccard similarity at least 0.1 (`matching/jaccard_similarity.py`). Jaccard is shared tags divided by all distinct tags: Hari {music, AI} and Sam {music, chess} give 1 / 3.
4. **Not recently matched:** no match for this pair in the last 24 hours (`matching/pair_cooldown.py`).

The exact distance is then turned into a rough label by `proximity/distance_bucket.py`, and only that label is ever stored in the match.

## 3. Which files call which

```mermaid
flowchart TD
    server[server.py] --> location_routes & match_routes & chat_routes & profile_routes & signup_and_login_routes
    server --> regular_cleanup[cleanup/regular_cleanup.py]
    location_routes --> current_user[login/current_user.py]
    location_routes --> save_latest_location & delete_old_locations & create_matches
    create_matches --> nearby_users --> distance_in_meters
    create_matches --> jaccard_similarity & pair_cooldown & distance_bucket
    match_routes --> read_pending_matches & answer_match & read_connected_matches & expire_old_matches
    answer_match --> match_status[consent/match_status.py]
    chat_routes --> send_message & read_messages --> chat_access[chat/chat_access.py]
    regular_cleanup --> delete_old_locations & expire_old_matches
    signup_and_login_routes --> create_account & check_login --> password_hashing
    signup_and_login_routes --> login_tokens
```

Routes are deliberately thin: they check the input and call one feature function. All rules live in the feature folders, so each can be read and tested on its own.

## 4. Consent is a small state machine

`consent/match_status.py` allows only these moves. Nothing ever leaves a final state, so a late yes cannot revive an expired match and a connection cannot silently turn back into a decline.

```mermaid
stateDiagram-v2
    [*] --> pending: create_matches.py
    pending --> connected: both answered yes
    pending --> declined: either answered no
    pending --> expired: 120 s passed
    connected --> [*]
    declined --> [*]
    expired --> [*]
```

What each phone may see in each state:

| State | What the phone gets |
|---|---|
| pending | match id, "within 50 m", number of shared tags. **No name, no email, no tags.** |
| connected | the other person's **first name** and the **shared tags** only. Never email, user id or location. |
| declined, expired | nothing |

Two people answering at the same moment cannot overwrite each other: `answer_match.py` locks the match row while it reads and writes it.

## 5. The buzz and the reveal on the phone

```mermaid
sequenceDiagram
    participant A as Phone A
    participant S as Server
    participant B as Phone B
    A->>S: GET /matches/pending (every 5 s)
    S-->>A: [{id 7, "within 50 m", 1 shared}]
    Note over A: vibrate, show BuzzPrompt
    A->>S: POST /matches/7/answer yes
    S-->>A: pending (waiting for B)
    B->>S: POST /matches/7/answer yes
    S-->>B: connected
    A->>S: GET /matches/connected (every 5 s)
    S-->>A: [{id 7, "Sam", ["music"]}]
    Note over A: vibrate, show RevealPrompt
```

## 6. Chat downloads only what is new

Message ids only grow. The phone remembers the newest id it has and asks for anything above it, so a long chat is not downloaded again every 3 seconds.

```mermaid
sequenceDiagram
    participant Phone as useCheckForMessagesEvery3Seconds.ts
    participant S as chat_routes.py
    Phone->>S: GET /chat/7/messages?after_id=0
    S-->>Phone: [#1 "Hi Sam", #2 "Hey!"]
    Note over Phone: remember newest = 2
    Phone->>S: GET /chat/7/messages?after_id=2
    S-->>Phone: [] (nothing new)
    Phone->>S: GET /chat/7/messages?after_id=2
    S-->>Phone: [#3 "Coffee?"]
```

Only the two people of a **connected** match can read or write (`chat/chat_access.py`). Anyone else gets 404, as if the chat did not exist; before both said yes it is 403.

## 7. Logging in without storing passwords

- `login/password_hashing.py` stores `pbkdf2_sha256$200000$salt$hash`, never the password. A random salt per user means two equal passwords look different. Checking redoes the same slow hash and compares in constant time.
- `login/login_tokens.py` hands out a random 43 character token. The phone keeps it in encrypted storage (`saved_login/login_token_storage.ts`) and sends it as `Authorization: Bearer <token>` with every request.
- `login/current_user.py` turns that header into a user id. Every protected route depends on it, so a missing or made-up token gets 401 before any feature code runs.

## 8. Keeping data short-lived

`cleanup/regular_cleanup.py` starts with the server and runs every 30 seconds, even when no phone is sending anything. It deletes positions older than 2 minutes and expires pending matches older than 2 minutes. This is why the `latest_locations` table is empty a couple of minutes after everyone closes the app.

## 9. Five things to be able to explain

1. **The phone polls.** Three timers (15 s location, 5 s matches and connections, 3 s chat) ask one FastAPI server; phones never talk to each other.
2. **Matching runs on every location update:** fresh within 2 minutes, within 200 m (haversine), at least one shared tag with Jaccard at least 0.1, and not matched in the last 24 hours.
3. **Consent is a state machine** (pending to connected, declined or expired) and nothing identifying leaves the server before "connected": only a distance bucket and a count.
4. **Privacy by design in version 1:** no exact location is ever shown, GPS is deleted after 2 minutes by a background tidy-up, passwords are salted PBKDF2 hashes, and every endpoint checks the login token.
5. **It is built to grow:** small single-purpose files, all rules in `settings.py`, 51 automated tests including the full demo story, features on their own git branches, and a roadmap that swaps each simple piece (polling, raw GPS, Jaccard) for a stronger one later.

## 10. Version 2 additions

### One check instead of four

The phone used to ask for buzzes, connections and messages separately. Now it makes one small request every 5 seconds, `GET /updates`, and only while the app is on screen. The answer drives the buzz sheet, the reveal sheet and every badge. It never writes to the database, so hundreds of phones checking often stay cheap; expiry is done by the 30 second tidy-up.

```mermaid
sequenceDiagram
    participant Phone as UpdatesContext.tsx
    participant S as updates/read_updates.py
    Phone->>S: GET /updates (every 5 s, app open only)
    S-->>Phone: pending_matches, connection_ids, unread total, friend requests, event name
    Note over Phone: new pending id: buzz sheet<br/>new connection id: reveal sheet<br/>counts: tab badges
```

### Conference mode

```mermaid
flowchart LR
    Create["Organiser creates<br/>'MHacks 2026'"] --> Code["join code K7MPQ2"]
    Code --> Join["Attendees join with the code"]
    Join --> Rule{"create_matches.py:<br/>same event?"}
    Rule -- "yes, within 500 m" --> Match["pending match"]
    Rule -- "no (campus or another event)" --> None["never matched"]
```

Campus users and event attendees never mix. When the event ends, the tidy-up removes the memberships and everyone is back in campus mode.

### Travel mode without tracking

```mermaid
sequenceDiagram
    participant Phone as TravelContext.tsx (on the phone)
    participant S as travel/ on the server
    Note over Phone: GPS to "Chicago, Illinois"<br/>done on the phone (reverseGeocodeAsync)
    Phone->>S: POST /travel/city {city, region, country} (only with a switch on)
    S-->>Phone: friends in the same city who chose to be visible
    Note over Phone: "Sam is in Chicago too!"
```

The server never receives GPS for travel, only a city name, only while a switch is on, only shown to friends, and forgotten after 12 hours or the moment both switches go off.

### Friends are a separate step

Connecting (both said yes) makes a chat, not a friendship. From the chat one person taps **Add friend** and the other accepts. Only friends can see each other in travel mode, and a declined request is never announced to the sender.
