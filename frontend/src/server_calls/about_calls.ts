// GET and PUT /about: questions answered in your own words, matched by meaning instead of keywords.

import { callServer } from "./call_server"; // shared request helper

export type AboutQuestion = { key: string; question: string; hint: string };
export type About = {
  questions: AboutQuestion[];
  answers: Record<string, string>; // {question key or "topic:<my title>": what I wrote}
  max_characters: number; // per answer
  max_own_topics: number; // topics people may add themselves
  ai_service: string | null; // who else reads the answers to match people, or null when only the Tangent server does
};

export async function getAbout(loginToken: string): Promise<About> {
  return callServer<About>("/about", "GET", loginToken);
}

export async function saveAbout(loginToken: string, answers: Record<string, string>): Promise<About> {
  return callServer<About>("/about", "PUT", loginToken, { answers: answers });
}
