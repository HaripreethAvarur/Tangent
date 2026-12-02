"""The questions people can answer in their own words. Any of them may be left empty."""

ABOUT_QUESTIONS: list[dict[str, str]] = [
    {"key": "talk_for_hours", "question": "What could you talk about for hours?",
     "hint": "The topics that make you lose track of time."},
    {"key": "working_on", "question": "What are you working on or curious about right now?",
     "hint": "A project, a class, a question you keep coming back to."},
    {"key": "good_conversation", "question": "What kind of conversation would make your day?",
     "hint": "Swapping ideas, finding a co-founder, a running buddy, someone to practise a language with..."},
    {"key": "about_me", "question": "Anything else about you?",
     "hint": "Whatever you would want a new friend to know."},
]

QUESTION_KEYS: set[str] = {question["key"] for question in ABOUT_QUESTIONS}  # for checking what people send
