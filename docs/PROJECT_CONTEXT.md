# Project context

## Course

This is the semester project for an open source innovation and impact course (CSE 598) at the University of Michigan, Fall 2026. The project is judged on whether a real product works, not on research. The final deliverable is a working open-source repo and a live demo.

## The idea in plain words

When you walk across campus you pass dozens of people and talk to none of them. One of them could be a future friend or co-founder. Tangent uses an algorithm not to remove chance from life but to bring it back. You pick some interests. When someone with shared interests is physically near you, both phones buzz with one question: "Someone near you shares your interests, want to say hi?". If both say yes, you see each other's first name and shared interests and can message, and since you are already close, you can just meet.

It is a nudge to talk to a stranger, not a dating app.

## Three things that make it different

1. It works **right now**, while you are near each other (Happn, for example, only shows people after you crossed paths).
2. **Both people must agree** before anything is revealed.
3. **Nobody sees anyone's location.** The other person only sees a rough distance like "within 100 m".

## Feedback from the professor (meeting summary)

- The full architecture (H3 hexagons, rotating IDs, Redis, local LLM, guardrails, push notifications, SSO) is far too complex to start with.
- Build the minimal end-to-end thing first: a React Native app (Expo Go) that reads GPS and sends it to a FastAPI server. Then iterate, adding one feature at a time.
- Do not split the team by architecture layer (one person frontend, one backend), because then nothing works until everyone finishes. One person builds a fully working skeleton repo. Then each teammate adds a whole feature on a branch and merges it when it works. If someone drops out, the app is only missing a feature, not broken.
- After each piece works, have a chat with the AI about how it was implemented, with diagrams, to understand it.

## Team

The team is now effectively one main builder (me) plus one teammate who may take a feature later. The repo must stay easy for a newcomer to pick up a single feature.

## Use cases, in order

1. Campus: meet anyone at U-M (this is version 1).
2. Conferences: bounded event, guaranteed crowd (later).
3. City acquaintance mode with a bigger distance (later).

## Original full design

The full design I presented (25 components) is summarised in `docs/ROADMAP.md`, mapped to the version where each piece arrives. It is the long-term direction, not the current task.
