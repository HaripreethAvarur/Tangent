// GET /matches/pending: asks whether someone nearby was matched with me.

import { callServer } from "./call_server"; // shared request helper

// Everything the server reveals before both people said yes. No name, no email, no tags.
export type PendingMatch = { id: number; distance_bucket: string; number_of_shared_tags: number };

export async function getPendingMatches(loginToken: string): Promise<PendingMatch[]> {
  const answer = await callServer<{ pending_matches: PendingMatch[] }>("/matches/pending", "GET", loginToken);
  return answer.pending_matches;
}
