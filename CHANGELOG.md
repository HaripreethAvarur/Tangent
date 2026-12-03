# Changelog

All notable changes to Tangent. The format follows [Keep a Changelog](https://keepachangelog.com), and versions follow [semantic versioning](https://semver.org). The full story, with every problem met and decision taken, is in [docs/DEVELOPMENT_LOG.md](docs/DEVELOPMENT_LOG.md).

## [Unreleased]

## [2.4.2] - 2026-12-03: JacHacks demo event

### Changed
- The online demo event is now **JacHacks** (code `JACHAX`, settings `DEMO_EVENT_CODE` and `DEMO_EVENT_NAME`), and its 10 demo attendees are hackers on its tracks (Agentic AI, Fintech, Social Impact, Best Jac Builder, Best Startup Idea, Content) who talk about their projects.
- Demo people now follow changes to `personas.json`: existing accounts get the new name, interests and answers when the server starts, so nobody has to delete them.

## [2.4.1] - 2026-12-03: one buzz at a time

### Fixed
- When several buzzes arrived together (for example at an event), the next status check replaced the buzz on screen before the person could answer it. A new buzz now waits until the sheet on screen is closed, and each buzz still appears only once.

## [2.4.0] - 2026-12-03: alpha test, online events, your own topics

### Added
- **Your own topics:** on About you, people add up to 5 topics of their own (a title and as much writing as they like) next to the fixed questions. They are matched by meaning like everything else, and stay private.
- **Long writing is read in full:** the language model reads each answer separately, in pieces of about 120 words, and averages them. Before, it read only about the first 200 words of everything together.
- **Speak instead of type:** a tip on About you points to the keyboard microphone, which works in every box in Expo Go.
- **Online events:** a switch when creating an event. Attendees match wherever they are; the buzz says "at your online event" and never shows a distance. People outside the event never match its attendees.
- **Demo people for alpha testing** (`DEMO_PEOPLE_ENABLED`): 15 personalities run by the server, always labelled "(demo)". 10 attend the online event `MEETUP`, taking turns being online; 5 stand at North Campus buildings and match only within 120 m. They say yes, send an opening message, reply in their own voice and accept friend requests.
- `scripts/delete_all_accounts.py` empties the database after typing a confirmation.
- [docs/ALPHA_TEST.md](docs/ALPHA_TEST.md): the alpha test plan.

## [2.3.2] - 2026-12-03: full health check

### Security
- Server: FastAPI 0.115.6 to 0.165.1, which brings Starlette 0.41.3 to 1.10.0 and closes 14 known Starlette advisories; pytest 8.3.4 to 9.2.0 (one advisory). `pip-audit` now reports no known vulnerabilities.
- App: cross-spawn updated (critical advisory, Windows only), and Expo's fingerprint tool pinned to minimatch 11 (moderate advisory). `npm audit --omit=dev` now reports no known vulnerabilities in anything the app ships with.

### Fixed
- The radar card no longer shows "Discovery paused" for a moment at launch; it says "Getting ready" until the saved switch is read.
- Build leftovers of `tangent-core` (`build/`, `*.egg-info`) were committed by mistake; they are removed and ignored.

### Changed
- Expo 58.1.1 and expo-location 58.0.24, the versions Expo Go expects.

## [2.3.1] - 2026-12-03: polish and safer discovery switch

### Changed
- **New look:** a deeper violet palette, a dark night gradient on the welcome screen and the radar card, larger screen titles, rounder corners and a thin edge on cards. The tab bar highlights the current tab, buttons shrink slightly when pressed and wrap long titles, and small buttons are at least 44 points tall.
- **Radar card:** a live status pill (Live nearby, Starting, Paused, Connection issue, Location access) read out by screen readers. The radar pulses only while a location has actually reached the server and the screen is visible.
- Sheets scroll on small phones and respect reduce motion; the welcome screen scrolls too.

### Fixed
- Pausing discovery while a location was still being sent could leave that location on the server. Pausing now stops sends at once, waits for a send already on its way, and then deletes the location. A GPS reading that arrives after a pause is never sent.
- Discovery starts paused until the remembered switch has loaded, the switch is locked while it saves, and location permission is checked again when coming back from Settings.
- If loading a new connection failed, the reveal could open empty; it now tries again on the next check.

## [2.3.0] - 2026-12-01: matching by meaning

### Added
- **About you:** four questions answered in your own words (Profile, and a card on Discover until you write). Answers are never shown to anyone.
- **Matching by meaning:** a free language model running on the server (all-MiniLM-L6-v2 through fastembed) compares what people mean, so a pair can match by their writing even with no interest tags in common. The buzz says "seems to have a lot in common with you".
- **Optional AI judge:** any chat-completions service (free tier or self-hosted) refines matches and writes one line on why two people might click, revealed only after both say yes. Asked once per pair until someone edits, only when the local model already sees overlap, never with names or contact details; malformed replies are ignored and matching falls back to the local model.
- Five new privacy promises with tests: nothing written is ever shown, contact details are removed first, the judge gets no names, manipulative text cannot force a match, answers are exportable and clearable.

### Fixed
- Found while testing: the language model first read the questions along with the answers, which made any two answers to the same question look similar. It now reads only the answers.

## [2.2.0] - 2026-12-01: safety and preferences

### Added
- **Block and report** from the "..." menu in a chat. A block hides the connection, chat and friendship for both people and they never match again; nobody is told who blocked them. A report goes to the maintainers with a reason and blocks at once. Profile, Blocked people lists blocks with Unblock.
- **Matching preferences** in Profile: discovery distance (campus 200 m or area 1 km; both people's choices must allow a match) and quiet hours in the phone's own time zone.
- A "within 1 km" distance label (`tangent-core` 0.2.0).
- Screen readers announce a new buzz and a new match; the radar respects reduce motion; the event attendee count refreshes every 30 seconds.

### Changed
- Matching now runs right after the location answer is sent, so phones get their answer sooner.

## [2.1.0] - 2026-12-01: open-source release

### Added
- **People control their data:** delete your account (asks for email and password again) and download everything kept about you, from the Profile tab.
- **Abuse protection:** rate limits on log in (per email and per address), sign up and chat messages.
- **AGPL source link:** `GET /v1/source` and a Profile row link to the exact source code and commit the server runs.
- **Stable API under `/v1`.** Old paths keep working for apps released before.
- **`docs/PRIVACY.md`:** every piece of data, how long it is kept and who sees it, with each promise linked to the test that proves it. CI fails if a linked test disappears.
- **`tangent-core`:** a dependency-free Python package for distance labels, search boxes, interest overlap and the consent state machine, reusable by other projects.
- **Run it anywhere:** every matching rule and the interest list are configurable through the environment; Docker and `docker compose`; a fork-friendly `app.config.ts`; `scripts/seed_demo_data.py`; [docs/SELF_HOSTING.md](docs/SELF_HOSTING.md); a Deploy to Render button.
- **Quality:** ruff and ESLint, app tests with Jest and React Native Testing Library, backend tests on PostgreSQL in CI, CodeQL, OpenSSF Scorecard, Dependabot, pre-commit hooks.
- **Community:** contributing guide, code of conduct, security policy, governance, issue and pull request templates, good first issues, accessibility statement.
- **Translations:** the app follows the phone's language; English and a first Spanish translation.
- **Accessibility:** buttons, rows, chips, tabs and switches describe themselves to screen readers; the chat keyboard handling from a teammate's device testing.

### Fixed
- Chat times were in the database's time zone on PostgreSQL servers outside UTC; they are now always UTC.
- React hook issues found by the new linter (the radar animation and travel reporting touched refs while rendering).
- The API docs page could not send the login token; it now has an Authorize button.

## [2.0.0] - 2026-11-30: version 2

### Added
- A redesigned app: design system, five tabs (Discover, Events, Travel, People, Profile), onboarding, animated radar, buzz and reveal sheets, chat list with previews and unread badges.
- **Conference mode:** create an event, share a 6 character code, match only with attendees within the venue.
- **Friends,** separate from connections: request, accept or quietly decline, remove.
- **Travel mode:** opt in, city level only, friends only.
- **Scale:** indexes, a database-narrowed nearby search, connection pooling, one combined `GET /updates` check, polling paused in the background, login tokens that expire, log out on the server, pause discovery.

## [1.0.0] - 2026-11-30: the MVP

### Added
- Sign up, log in and interest tags; GPS every 15 seconds while the app is open.
- Matching within 200 m on shared interests (Jaccard), a 24 hour pair cooldown, the buzz.
- Mutual consent: names revealed only after both say yes within 2 minutes.
- Chat between connected people.
- Hosting on Render with PostgreSQL; the phone app through Expo Go; a background tidy-up that deletes positions after 2 minutes.

[Unreleased]: https://github.com/HaripreethAvarur/Tangent/compare/v2.3.0...HEAD
[2.3.0]: https://github.com/HaripreethAvarur/Tangent/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/HaripreethAvarur/Tangent/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/HaripreethAvarur/Tangent/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/HaripreethAvarur/Tangent/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/HaripreethAvarur/Tangent/releases/tag/v1.0.0
