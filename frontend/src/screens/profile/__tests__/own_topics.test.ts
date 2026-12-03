// Own topics: split out of the saved answers for editing, joined back for saving, with clear messages for mistakes.

import { joinAnswers, splitAnswers } from "../own_topics";

test("own topics are split from the fixed questions and joined back", () => {
  const saved = { about_me: "Hi", "topic:Formula 1": "Every race." };
  const { fixed, topics } = splitAnswers(saved);
  expect(fixed).toEqual({ about_me: "Hi" });
  expect(topics).toEqual([{ title: "Formula 1", answer: "Every race." }]);
  expect(joinAnswers(fixed, topics)).toEqual(saved);
});

test("empty topics are dropped and half-filled ones explain what is missing", () => {
  expect(joinAnswers({}, [{ title: " ", answer: "" }])).toEqual({});
  expect(joinAnswers({}, [{ title: "", answer: "text" }])).toBe("Give each of your topics a title.");
  expect(joinAnswers({}, [{ title: "Chess", answer: " " }])).toBe("Write something for each of your topics, or remove it.");
  expect(joinAnswers({}, [{ title: "Chess", answer: "a" }, { title: "chess", answer: "b" }])).toBe("Two of your topics have the same title.");
});
