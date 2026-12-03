// Own topics: people add up to 5 topics of their own next to the fixed questions. The server stores each
// as "topic:<title>": answer, so here we split them out for editing and join them back for saving.

export const OWN_TOPIC_PREFIX = "topic:";

export type OwnTopic = { title: string; answer: string };

export function splitAnswers(answers: Record<string, string>): { fixed: Record<string, string>; topics: OwnTopic[] } {
  const fixed: Record<string, string> = {}; // answers to the fixed questions
  const topics: OwnTopic[] = []; // topics in the order they were saved
  for (const [key, answer] of Object.entries(answers)) {
    if (key.startsWith(OWN_TOPIC_PREFIX)) topics.push({ title: key.slice(OWN_TOPIC_PREFIX.length), answer });
    else fixed[key] = answer;
  }
  return { fixed, topics };
}

// Everything to save, or a message saying what to fix first. Empty topics are dropped quietly.
export function joinAnswers(fixed: Record<string, string>, topics: OwnTopic[]): Record<string, string> | string {
  const filled = topics.filter((topic) => topic.title.trim() || topic.answer.trim());
  if (filled.some((topic) => !topic.title.trim())) return "Give each of your topics a title.";
  if (filled.some((topic) => !topic.answer.trim())) return "Write something for each of your topics, or remove it.";
  const titles = filled.map((topic) => topic.title.trim().toLowerCase());
  if (new Set(titles).size !== titles.length) return "Two of your topics have the same title.";
  return { ...fixed, ...Object.fromEntries(filled.map((topic) => [OWN_TOPIC_PREFIX + topic.title.trim(), topic.answer])) };
}
