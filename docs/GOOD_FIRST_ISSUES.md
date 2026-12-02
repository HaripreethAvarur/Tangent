# Good first issues

Ready-made issues for new contributors. Each lists the files to touch and what "done" means. Maintainers can paste them into GitHub with the labels **good first issue** and **help wanted**.

### 1. Translate the remaining screens
Move the English text of one screen (for example the Events tab) into `frontend/src/i18n/translations/en.ts` and use `t()`; add the Spanish text to `es.ts`.
**Files:** one screen in `frontend/src/screens/`, the two translation files. **Done when:** the screen shows Spanish on a Spanish phone and `npm run check` passes.

### 2. Add a new language
Copy `es.ts` to a new file (French, Hindi, Mandarin, ...), translate, and add it to `LANGUAGES` in `frontend/src/i18n/t.ts`.
**Done when:** the translation test passes.

### 3. Dark mode
Add dark colours to `frontend/src/theme/theme.ts` and switch with `useColorScheme()`.
**Done when:** every screen is readable in dark mode and the colours pass WCAG AA.

### 4. Show when an event ends
Show "ends in 3 hours" on the Events tab instead of only the end time.
**Files:** `frontend/src/screens/events/CurrentEventCard.tsx`.

### 5. Quiet hours on the Discover tab
When quiet hours are on, show "Quiet hours until 08:00" under the radar.
**Files:** `frontend/src/screens/discover/DiscoveryCard.tsx`, `server_calls/preference_calls.ts`.

### 6. Save the data export as a file
Profile, Download my data shares JSON as text; save it as a `.json` file instead (for example with `expo-file-system` and `expo-sharing`).

### 7. A moderation script for reports
`backend/scripts/list_reports.py` that prints recent reports (reason, date, details) for maintainers, using `DATABASE_URL`, never printing emails.

### 8. More tangent-core helpers
Add a function that turns a list of nearby people into a "how many people around" count without revealing anyone, with tests in `backend/tangent_core/tests/`.

### 9. Unread count on the app icon
Show the unread message count as the app icon badge while the app is open.

### 10. More app tests
Add tests for `EmptyState`, `ToggleRow`, `SegmentedControl`, `ChatBubble` or `MatchingPreferencesScreen` in a `__tests__` folder next to them.

### 11. Typed API client
Generate TypeScript types for the app from `GET /openapi.json` (for example with `openapi-typescript`) and use them in `frontend/src/server_calls/`.

### 12. Measure colour contrast
Check every text colour in `frontend/src/theme/theme.ts` against its background for WCAG AA, and adjust any that fail.
