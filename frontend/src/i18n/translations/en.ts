// English, the base language. Every key the app uses is here; other languages may translate any subset.
// Values can contain {name} placeholders, filled in by t("key", { name: value }).

export const english = {
  "tabs.discover": "Discover",
  "tabs.events": "Events",
  "tabs.travel": "Travel",
  "tabs.people": "People",
  "tabs.profile": "Profile",
  "welcome.tagline": "Meet the people around you who love what you love.",
  "welcome.promiseBuzz": "Get a gentle buzz when someone nearby shares your interests",
  "welcome.promiseConsent": "Names are revealed only if you both say yes",
  "welcome.promiseLocation": "Nobody ever sees your location, only a rough distance",
  "welcome.createAccount": "Create an account",
  "welcome.haveAccount": "I already have an account",
  "buzz.someone": "Someone {distance}",
  "buzz.atOnlineEvent": "at your online event",
  "buzz.sharesOne": "shares 1 of your interests",
  "buzz.sharesMany": "shares {count} of your interests",
  "buzz.byAnswers": "seems to have a lot in common with you",
  "buzz.question": "Want to say hi? Your name is shared only if you both tap yes.",
  "buzz.waiting": "You said yes! Waiting for them (up to 2 minutes). We will let you know.",
  "buzz.yes": "Yes, say hi",
  "buzz.notNow": "Not now",
  "buzz.gotIt": "Got it",
  "buzz.announce": "Someone nearby shares your interests. Want to say hi?",
  "reveal.kicker": "IT'S A MATCH",
  "reveal.title": "You matched with {name}!",
  "reveal.bothLike": "You both like",
  "reveal.why": "Why you might click",
  "reveal.closeBy": "They are close by. Say hi in the chat and find each other.",
  "reveal.sayHi": "Say hi",
  "reveal.later": "Later",
};

export type TranslationKey = keyof typeof english; // TypeScript refuses keys that do not exist
