# Demo script

How to run the live demo against the hosted server, and what to check at each step. This is what "done" means for version 1.

Server: `https://tangent-backend-l33x.onrender.com`. Commands below are run from the `backend` folder on any machine that has the repo and its virtual environment (Great Lakes works for everything except reading the database directly, see the README).

## The day before

| Check | How | What you should see |
|---|---|---|
| Database still alive | Render dashboard, `tangent-db` | Status **Available**. The free database is deleted on **2026-12-24**; see `docs/DEPLOYMENT.md` to renew it. |
| Both phones on the newest app | Fully close Expo Go, open the newest update with **Preview** on expo.dev | Nearby screen has **My connections**; Connected list says **Tap to chat** |
| Haptics on (iPhone) | Settings, Sounds and Haptics | Haptics on, including in silent mode. Otherwise the popup shows but the phone does not vibrate. |
| Location permission | iPhone Settings, Expo Go, Location | **While Using the App** |
| Test accounts removed | On a Mac, `python scripts/delete_test_accounts.py`, then again with `--yes` (see `docs/DEPLOYMENT.md`) | Lists only `@example.com` accounts, then "Deleted ..." |
| Two demo accounts ready | Sign up on each phone | Phone A: Hari with **music** and **AI and machine learning**. Phone B: Sam with **music** and **chess**. |

## Ten minutes before

```bash
../.venv/bin/python scripts/check_live_server.py --server https://tangent-backend-l33x.onrender.com
```

Wait for **ALL PASSED**. This also wakes up the free Render server, which sleeps after 15 minutes without traffic and needs up to a minute to wake. It leaves two `livecheck_...@example.com` accounts in the ocean; they cannot match anyone real.

Then open the app on both phones and leave them on the Nearby screen. **Last sent** should update every 15 seconds.

## The demo, step by step

| Step | What to do | What to check |
|---|---|---|
| 1 | Show the server is live: open `/health` in a browser | `{"status":"ok"}` |
| 2 | Show both profiles (Nearby screen greets "Hi Hari" and "Hi Sam" with their interests) | The interests differ except for **music** |
| 3 | Stand within 200 m of each other with both apps open | Within about 20 seconds both phones vibrate: **"Someone within 50 m shares 1 of your interests. Want to say hi?"** No name, no tags. |
| 4 | Both tap **Yes** | The first phone shows "Waiting for them to say yes". Within about 5 seconds of the second yes, both show **"You matched with Sam!"** / **"You matched with Hari!"** and **"You both like music."** |
| 5 | Tap **Say hi in chat** and exchange a message | The message appears on the other phone within about 3 seconds, blue on the sender's side, grey on the receiver's |
| 6 | Stay together (or close and reopen the apps) | **No second buzz** for the same pair (24 hour cooldown) |
| 7 | Close both apps, wait 2 to 3 minutes, show the database | `latest_locations` is empty: the server keeps GPS data for at most 2 minutes, and a background tidy-up removes it every 30 seconds even when no phone is sending |

For step 7, run the database query from the README on a Mac (Great Lakes blocks the database port). Expect `LATEST LOCATIONS` to have no rows.

## Things worth saying during the demo

- **Nothing is revealed before both say yes.** The buzz only carries a rough distance and a count of shared interests. The server code that answers before consent never reads names at all, and sends only the number of shared tags, never which ones.
- **Nobody sees anyone's location.** Phones only ever see "within 50 m", "within 100 m" or "within 200 m".
- **GPS is kept for at most 2 minutes.**
- **Each pair is matched at most once a day**, so nobody gets buzzed over and over by the same person.

## Solo rehearsal (one phone)

```bash
../.venv/bin/python scripts/fake_nearby_user.py --latitude <lat> --longitude <lon> --server https://tangent-backend-l33x.onrender.com
```

Use the coordinates on the Nearby screen. A new fake "Sam" (AI and machine learning, music) stands 30 m north, says yes, and replies in chat within about 15 seconds.

## If something goes wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| App stuck on "Connecting" | Server asleep | Wait a minute, tap **Try again** |
| Red error on Nearby | No internet, or location permission off | Check Wi-Fi or data, and the permission |
| No buzz | Not within 200 m, no shared interest, app not on Nearby, or same pair matched in the last 24 hours | Check **Last sent** is recent on both phones; use a fresh pair of accounts if needed |
| Popup but no vibration | iPhone haptics off | Settings, Sounds and Haptics |
| Fake user prints "Matched!" but the phone shows nothing | Phone on an older app version | Fully close Expo Go and open the newest update with **Preview** |
| "This match is already expired" | More than 2 minutes passed before the second yes | Expected; it will not buzz the same pair again for 24 hours |
