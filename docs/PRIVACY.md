# Privacy in Tangent

Tangent's whole point is meeting people nearby, so it handles sensitive data: where you are, who you meet, and what you say. This page lists exactly what is kept, for how long, and who can see it, and links every promise to the automated test that checks it. The tests run on every pull request, and `backend/tests/test_privacy_promises_documented.py` fails if a test linked here is renamed or removed, so this page cannot silently drift away from the code.

## The data we keep

| Data | Why | Kept for | Who can see it |
|---|---|---|---|
| Email | Logging in | Until you delete your account | Only you (never shown to anyone else, never in a buzz or a reveal) |
| First name | Shown after a mutual yes | Until you delete your account | You, and people who both said yes with you |
| Password | Logging in | Stored only as a salted PBKDF2 hash (200,000 rounds) | Nobody, not even the server operator, can read it |
| Interest tags | Matching | Until you change them | You. Others see only shared tags, and only after a mutual yes |
| Latest GPS position | Finding people within 200 m | At most 2 minutes; deleted at once when you pause discovery | Nobody. Others only ever see "within 50 m", "within 100 m", "within 200 m", "within 500 m" or "within 1 km" |
| Matches | Consent | Until you delete your account | The two people in it; before a mutual yes, only a distance label and a count of shared tags |
| Chat messages | Talking after a mutual yes | Until you delete your account | Only the two people in the chat |
| Friendships | Travel mode | Until either person removes it or deletes their account | The two friends |
| Travel city | Travel mode | Only while a travel switch is on; at most 12 hours without an update | Friends who are travelling to the same city |
| Event membership | Conference mode | Until you leave or the event ends | Nobody sees who is in an event, only how many |
| "About you" answers | Matching by meaning instead of keywords | Until you change or clear them, or delete your account | Nobody. Never shown to anyone, not even after a match. Read by the language model on the server, and by the optional AI judge if the operator configured one (the app names it on the About you screen). Contact details are removed first |
| Meaning fingerprint | Comparing answers quickly | Replaced whenever you edit your answers | Nobody; 384 numbers worked out from your answers on the server |
| AI judge verdicts | Asking the judge once per pair | Replaced when either person edits; deleted with either account | The one-line reason is shown to the two people only after both said yes |
| Matching preferences | Your distance and quiet hours | Until you change them or delete your account | Only you |
| Login tokens | Staying logged in | 60 days, or until you log out | Nobody; the phone keeps its own in encrypted storage |
| Blocks | Keeping someone away from you | Until you unblock or either account is deleted | Only you see who you blocked; the blocked person is never told |
| Reports | Safety review by the maintainers | Kept for safety; when an account is deleted, its id is removed from the report | The maintainers only |

## Promises and the tests that enforce them

**Nothing identifying before both say yes**
- A buzz contains only an id, a distance label and a number: `tests/test_matching.py::test_pending_match_never_reveals_who_it_is`
- Names and shared tags appear only after both say yes: `tests/test_consent.py::test_yes_plus_yes_connects_and_reveals_first_names`
- Any no reveals nothing: `tests/test_consent.py::test_any_no_declines_and_reveals_nothing`
- A late yes cannot reveal an expired match: `tests/test_match_expiry.py::test_match_expires_after_120_seconds`
- Nobody outside a match can answer it or see it: `tests/test_consent.py::test_cannot_answer_or_see_someone_elses_match`

**What you write stays private**
- A buzz never carries anything you wrote, and nor does a match after both say yes: `tests/test_about_you_matching.py::test_people_who_write_about_similar_things_match_without_shared_tags`
- Contact details are removed before your writing reaches the language model or a judge: `tests/test_contact_details_removed.py::test_contact_details_never_reach_the_language_model_or_judge`
- The judge gets no names, and its reason is revealed only after both say yes: `tests/test_ai_judge.py::test_the_judge_decides_and_its_reason_is_revealed_only_after_both_say_yes`
- Writing designed to game the judge cannot create a match with someone unrelated: `tests/test_ai_judge.py::test_manipulative_text_cannot_create_a_match_with_unrelated_people`
- Your answers are in your data export and can be cleared any time: `tests/test_about_you_matching.py::test_answers_are_checked_kept_private_and_in_my_export`

**Location is short-lived and never shown**
- Positions are deleted after 2 minutes, even when no phone is sending: `tests/test_regular_cleanup.py::test_cleanup_removes_old_positions_and_expires_old_matches`
- An old position is never matched: `tests/test_old_location_cleanup.py::test_stale_location_is_ignored_and_deleted`
- Pausing discovery deletes the position at once: `tests/test_scalability_and_sessions.py::test_paused_discovery_means_no_match`
- Only rough distance labels exist: `tangent_core/tests/test_distance_in_meters.py::test_distance_buckets`
- Event attendees and campus users never mix: `tests/test_events.py::test_attendees_match_across_the_venue_but_not_with_outsiders`
- In an online event nobody sees any distance, only "at your online event": `tests/test_online_events.py::test_online_event_attendees_match_far_apart_without_a_distance`
- People outside an online event never match its attendees: `tests/test_online_events.py::test_people_outside_an_online_event_never_match_its_attendees`

**Demo people are never passed off as real**
- When a server runs demo people for alpha testing, their first name always ends in "(demo)": `tests/test_demo_people.py::test_a_campus_demo_person_buzzes_at_their_building_says_yes_chats_and_accepts_friends`

**Chats are private to the two people**
- Strangers cannot read or send: `tests/test_chat_access.py::test_stranger_cannot_read_or_send`
- No chat before a mutual yes, or after a no: `tests/test_chat_access.py::test_no_chat_before_both_say_yes_or_after_a_no`
- Messages never carry anyone's user id: `tests/test_chat.py::test_sent_message_comes_back_trimmed_and_without_sender_id`

**Travel mode is city level, opt in, friends only**
- Nothing without opting in, and only friends are shown: `tests/test_travel.py::test_nothing_without_opting_in_or_being_friends`
- Switching off, or 12 hours, forgets the city: `tests/test_travel.py::test_turning_off_and_time_forget_the_city`
- A declined friend request is never announced: `tests/test_friends.py::test_asking_back_accepts_and_decline_stays_quiet`

**Blocking and reporting keep people away from you**
- A block hides the connection, chat and friendship for both, and the pair never matches again: `tests/test_block_and_report.py::test_a_block_hides_everything_for_both_and_stops_future_matches`
- Nobody is told who blocked them, and only the blocker can undo it: `tests/test_block_and_report.py::test_unblocking_brings_the_connection_back`
- A report is saved for review and blocks at once: `tests/test_block_and_report.py::test_a_report_is_saved_and_blocks`
- Reports survive account deletion without the deleted person's id: `tests/test_block_and_report.py::test_reports_survive_account_deletion_without_the_deleted_person`

**Accounts are protected and under your control**
- Passwords are never stored: `tests/test_password_hashing.py::test_hash_never_contains_the_password`
- Every private endpoint needs a login: `tests/test_missing_token.py::test_missing_token_is_rejected`
- Logging out kills the token everywhere: `tests/test_scalability_and_sessions.py::test_log_out_makes_the_token_useless`
- Tokens expire after 60 days: `tests/test_scalability_and_sessions.py::test_token_older_than_60_days_is_refused`
- Password guessing is stopped: `tests/test_rate_limits.py::test_password_guessing_is_stopped`
- Deleting your account removes everything it owned: `tests/test_account_control.py::test_deleting_an_account_removes_everything_it_owned`
- You can download your data, and it never includes other people's private details: `tests/test_account_control.py::test_export_has_my_data_and_nobody_elses_private_details`

## Threat model

**What Tangent protects against**
- *Someone nearby trying to find out who you are or where exactly you are:* they only learn a distance label and a count of shared interests, and only while you both have the app open.
- *Someone trying to track you over time:* positions are deleted after 2 minutes and never shown; the same pair is buzzed at most once a day.
- *Someone guessing your password:* attempts are limited per email and per internet address.
- *A stolen token:* log out ends it everywhere; tokens expire after 60 days.
- *A borrowed phone deleting your account:* deletion asks for your email and password again.
- *Unwanted attention after a decline:* nothing is revealed, and a declined friend request is never announced.

**What it does not protect against yet** (each is on the roadmap)
- *An outside AI judge* (optional, off by default) receives the answers of two nearby people, without names or contact details. Free tiers of some providers may use what they receive to train their models; operators should read their provider's terms and say so to their community.
- *The server operator* can see raw GPS for up to 2 minutes. Version 2 of the roadmap sends H3 hexagon cells instead, so the server never sees exact positions.
- *Two people comparing notes* ("did you get a buzz at 3:05 at the library?") can sometimes work out who was nearby. This is inherent to proximity apps; keeping the app closed in sensitive places is the only full protection.
- *Fake accounts:* any email can sign up. Rate limits slow mass sign ups and reports reach the maintainers; a U-M email check is on the roadmap (version 3).
- *Harassment inside a chat* is handled after the fact: block and report end all contact at once, but a first unpleasant message cannot be prevented.
- *A compromised server:* data is not end-to-end encrypted. Chats are short-lived conversations between people who just met; end-to-end encryption is a possible future contribution.

## Reporting a privacy problem

Please do not open a public issue. See [SECURITY.md](../SECURITY.md).
