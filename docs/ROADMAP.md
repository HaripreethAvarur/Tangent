# Roadmap: from version 1 to the full design

Do not build anything here until I ask. Each version must keep `python main.py` working and the demo script passing.

| Version | Adds | Pieces from the full design |
|---|---|---|
| 1 (MVP) | Signup, tags, GPS ping, 200 m radius, Jaccard matching, yes/no consent, polling chat | FastAPI, SQL database, consent state machine (simple form), Jaccard |
| 2 Privacy | Phone converts GPS to an H3 hexagon cell (resolution 10) before sending, so the server never sees raw GPS. Random session ID that changes every 15 minutes. Nearby search becomes "my cell plus its 6 neighbours". | Location sampler, H3 cell index, candidate filter |
| 3 Safety | Block and report buttons, blocked users never enter each other's candidates, U-M email check (code sent to an @umich.edu address) | Safety store, identity check |
| 4 Real time | Push notifications so the app works in the background, WebSocket chat, short-lived data moved to Redis with automatic expiry | Notifier, APNs / FCM, chat relay, presence cache, consent store |
| 5 Smarter matching (done in 2.3.0: answers in your own words, matched by meaning with a free local model) | Free-text bio, MiniLM sentence embeddings with cosine similarity, top 5 prefilter | Embedding model, cheap prefilter |
| 6 LLM judge (done in 2.3.0 as an optional judge for any chat-completions service, with guardrails and a fallback) | Local LLM scorer with input and output guardrails, validator against Jaccard and cosine, Jaccard-only fallback | Guardrails, LLM scorer, validator, fallback, audit log |
| 7 Scale and login | API gateway with rate limiting, U-M single sign-on, encrypted tag columns | API gateway, SSO, profile encryption |

## Features a teammate can take on a branch after version 1

Each of these touches mostly its own folder, so it can merge independently.

- Block and report (`backend/app/safety/`, one new screen): **done** in 2.2.0
- Distance setting per user (campus 200 m, area 1 km): **done** in 2.2.0
- Quiet hours (no buzz between chosen times): **done** in 2.2.0
- Conference mode (event code, only people with the same code match): **done** in the version 2 upgrade, together with friends, travel mode and a redesigned app (see `docs/DEVELOPMENT_LOG.md`)
