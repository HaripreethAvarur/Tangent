# Alpha test: Tangent in the real world

An **alpha test** is the first real-world test, run by the team itself before outside users (a **beta test**) see the app. Because a nearby-people app needs other people nearby, the live server runs **15 demo people** with their own personalities. They stand at real places, say yes, chat back and accept friend requests. Every demo person's name ends in "(demo)", so nobody mistakes them for a real person.

What to test:

1. **North Campus walk:** walk to five buildings and get buzzed at each one.
2. **Online event:** join the event `MEETUP` and match with demo attendees from anywhere.
3. **A real friend in another city:** you and a teammate create an online event, match, chat and become friends.
4. **Writing in your own words:** questions, your own topics and speaking instead of typing.

## Before you start (once)

1. **Start from an empty server (optional).** On a Mac, in the `backend` folder, with the database address from Render (Dashboard, tangent-db, Connections, External Database URL):

   ```bash
   read -s "DATABASE_URL?Paste the External Database URL: "; export DATABASE_URL
   python scripts/delete_all_accounts.py
   ```

   Type `DELETE EVERYTHING` when asked. This deletes every account, chat, match, event and friendship. Within about 10 seconds the server creates the 15 demo people again.
2. **Get the latest app:** close Tangent in Expo Go completely and open it again (twice if the update does not appear).
3. **Create your account.** Pick **3 to 6 interests**. A buzz needs at least one shared interest, and with very many interests each one counts for less. Then open **Profile, About you** and write a little: people also match by what they mean.

## Test 1: North Campus walk

Each of these demo people stands at one building and only buzzes people **within about 120 m**, so every building buzzes on its own. First check that you are **not in an event** (Events tab, Leave), because event attendees only match other attendees.

| Building | Demo person | Interests | Map |
|---|---|---|---|
| Beyster Building (Computer Science) | Noah | AI and machine learning, gaming, open source, coffee, startups | [map](https://www.google.com/maps?q=42.29297,-83.71611) |
| Duderstadt Center | Aisha | art, film, gaming, photography, AI and machine learning | [map](https://www.google.com/maps?q=42.29111,-83.71589) |
| Ford Robotics Building | Diego | robotics, soccer, running, startups, music | [map](https://www.google.com/maps?q=42.29461,-83.70958) |
| Moore Building (Music) | Clara | music, reading, travel, coffee, art | [map](https://www.google.com/maps?q=42.29014,-83.72101) |
| Art & Architecture Building | Sam | art, photography, cooking, hiking, film | [map](https://www.google.com/maps?q=42.28963,-83.71692) |

At each building:

1. Keep Tangent **open on screen** with Discover on (Expo Go cannot share location in the background).
2. Within about 15 to 30 seconds the phone buzzes: "Someone within 50 m shares 2 of your interests".
3. Tap **Yes**. The demo person says yes within about 10 seconds, and the reveal shows their name and your shared interests.
4. Open the chat. They send an opening message. Reply and they answer in their own voice, a few seconds later each time.
5. Tap **Add friend**; they accept within about 10 seconds.

If no buzz comes: check that the radar card says "Live nearby", walk closer to the entrance (GPS indoors can be 30 to 50 m off), and check that you share at least one interest. The same person buzzes you at most once every 24 hours.

## Test 2: Online event `MEETUP`

From anywhere (home is fine):

1. Events tab, **Join an event**, code `MEETUP`. The card says it is an online event.
2. Ten demo attendees take turns being online, about three at a time, changing every 4 minutes. Buzzes arrive one after another and say "Someone at your online event", never a distance.
3. Say yes, chat, add friends, as above.

| Attendee | Personality | Interests |
|---|---|---|
| Maya | Robotics PhD, dry humour | robotics, AI and machine learning, coffee, running |
| Arjun | Food-waste startup founder | startups, cricket, AI and machine learning, travel |
| Sofia | Film student, shoots on film | film, photography, art, reading |
| Jordan | Youth basketball coach | basketball, volunteering, music, cooking |
| Priya | Open source maintainer, blitz chess | open source, chess, coffee, reading |
| Leo | Home chef and guitarist | cooking, music, travel, soccer |
| Hana | Trail runner and photographer | hiking, photography, travel, running |
| Marcus | Indie game developer, esports caster | gaming, film, music, startups |
| Elena | Climate and wetlands researcher | volunteering, hiking, reading, AI and machine learning |
| Kenji | Jazz, chess and quiet cafes | chess, music, art, coffee |

Leave the event before the North Campus walk.

## Test 3: A real friend in another city

Connections normally need two people to be near each other. An **online event** removes the distance limit, so a teammate anywhere can connect with you.

1. Your teammate installs Expo Go, opens the Tangent link and creates an account. Choose **at least one interest in common**.
2. One of you: Events tab, **Create an event**, name it (for example "Team Tangent"), switch on **Online event**, create, and send the 6 character code to the other.
3. The other joins with the code. Both keep Tangent open on Discover with discovery on.
4. Within about 15 seconds both phones buzz. Both tap Yes, and the reveal shows each other's first name.
5. Chat for real. Then one taps **Add friend** and the other accepts in the People tab.
6. Optional, travel mode: on the Travel tab the teammate turns on "Let visiting friends see I'm here", and you turn on "I'm travelling" when you are in the same city.

## Test 4: Writing in your own words

1. Profile, **About you**: answer the questions in full sentences.
2. Under **Your own topics**, tap **Add a topic**, give it a title ("Formula 1") and write about it. Add up to 5.
3. Try speaking instead of typing: tap the **microphone on the phone keyboard** in any box.
4. Save. Someone whose writing means something similar can now match you even without a shared interest tag.

## What to write down

For each test: did it work, how long the buzz took, anything confusing, anything broken (a screenshot helps). Put problems in a GitHub issue or the team chat.

## Things to know

- The free server sleeps after 15 minutes without use. The first open after that takes up to a minute; the demo people wake up with it.
- Buzzes need the app open on screen: Expo Go cannot use location in the background.
- Quiet hours (Profile, Matching preferences) stop all buzzes; turn them off for testing.
- To switch the demo people off, set `DEMO_PEOPLE_ENABLED` to `false` in `render.yaml` (or in Render, tangent-backend, Environment) and push. Their accounts stay but stop answering; `scripts/delete_all_accounts.py` removes them.
