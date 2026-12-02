# Accessibility

Tangent is about meeting people in person, so it should work for everyone, including people who use a screen reader, large text or switch control.

## What works today

- **Screen readers (VoiceOver, TalkBack):** every button, list row, interest chip, tab, switch, back arrow and the send button announces what it is and its state ("Save, button, dimmed", "music, checkbox, checked", "Chats, tab, selected, 2 new"). Tappable people rows read the name and the last message.
- **Screen titles** are marked as headings, so people can jump between them.
- **The buzz is not only a vibration:** it always shows a sheet with text and two large buttons; haptics can be off.
- **Touch targets** are at least 44 by 44 points; small icons have extra tap area.
- **The keyboard never covers what you type:** forms scroll the focused field into view, and the chat bar moves with the keyboard.
- **Colour is never the only signal:** errors also have an icon and text, and the friend state is written out.
- **The app follows the phone's language** where a translation exists.

## Known gaps (good first contributions)

- Large text (Dynamic Type) is not tested at the largest sizes; some rows may need to wrap.
- Contrast of the faint grey hint text has not been measured against WCAG AA.
- The radar animation does not yet respect the "reduce motion" setting.
- Screen reader announcements for a new buzz and a new reveal (an accessibility announcement, not just the sheet).

## How to test

1. Turn on VoiceOver (iPhone: Settings, Accessibility, VoiceOver) or TalkBack (Android).
2. Walk through sign up, Discover, a buzz (use `scripts/fake_nearby_user.py`), the reveal, a chat and the Profile tab.
3. Every control should be reachable and should say what it does.

The app's component tests find controls the way a screen reader does (`getByRole("button", { name: "Save" })`), so missing labels make tests fail.

Please report accessibility problems with the bug template and the label "accessibility".
