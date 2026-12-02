# Good first issues

Ready-made issues for new contributors. Each lists the files to touch and what "done" means. Maintainers can paste them into GitHub with the labels **good first issue** and **help wanted**.

### 1. Translate the remaining screens
Move the English text of one screen (for example the Events tab) into `frontend/src/i18n/translations/en.ts` and use `t()`; add the Spanish text to `es.ts`.
**Files:** one screen in `frontend/src/screens/`, the two translation files. **Done when:** the screen shows Spanish on a Spanish phone and `npm run check` passes.

### 2. Add a new language
Copy `es.ts` to a new file (French, Hindi, Mandarin, ...), translate, and add it to `LANGUAGES` in `frontend/src/i18n/t.ts`.
**Done when:** the translation test passes.

### 3. Respect "reduce motion"
The Discover radar should stay still when the phone's reduce motion setting is on (`AccessibilityInfo.isReduceMotionEnabled`).
**Files:** `frontend/src/screens/discover/RadarPulse.tsx`.

### 4. Quiet hours
No buzz between two times the user chooses (for example 22:00 to 08:00).
**Files:** a new `backend/app/quiet_hours/` folder, a settings table, a check in `matching/create_matches.py`, a Profile row. **Done when:** a test shows no match is created during quiet hours.

### 5. Distance setting per user
Let each person choose campus (200 m) or city (2 km) radius; a match needs both radii to allow the distance.
**Files:** `backend/app/matching/create_matches.py`, profile endpoints, the Profile tab.

### 6. Block a person
From a chat, block the other person: they never match with you again and the chat closes for both.
**Files:** a new `backend/app/safety/blocks.py`, `matching/create_matches.py`, `chat/chat_access.py`, the chat header. Add the promise and its test to `docs/PRIVACY.md`.

### 7. Report a person
A Report button in the chat that records a reason for maintainers to review.
**Files:** a new table and endpoint in `backend/app/safety/`, the chat header.

### 8. Show event attendee count live
The Events tab refreshes its count only when opened; refresh it every 30 seconds while visible.
**Files:** `frontend/src/screens/events/EventsScreen.tsx`.

### 9. Screen reader announcement for a buzz
Announce "Someone nearby shares your interests" when the buzz sheet opens (`AccessibilityInfo.announceForAccessibility`).
**Files:** `frontend/src/components/BuzzSheet.tsx`.

### 10. More app tests
Add tests for `EmptyState`, `ToggleRow`, `SegmentedControl` or `ChatBubble` in a `__tests__` folder next to them.

### 11. Typed API client
Generate TypeScript types for the app from `GET /openapi.json` (for example with `openapi-typescript`) and use them in `frontend/src/server_calls/`.

### 12. Measure colour contrast
Check every text colour in `frontend/src/theme/theme.ts` against its background for WCAG AA, and adjust any that fail.
