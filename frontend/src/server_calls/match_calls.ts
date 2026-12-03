// The /matches endpoints: pending matches, answering yes or no, and connected matches.

import { callServer } from "./call_server"; // shared request helper
import { ChatMessage } from "./chat_calls"; // the preview message shape

// Everything the server reveals before both people said yes. No name, no email, no tags.
export const ONLINE_EVENT_LABEL = "at your online event"; // sent instead of a distance in an online event
export type PendingMatch = { id: number; distance_bucket: string; number_of_shared_tags: number; matched_by: "interests" | "answers" };

// Revealed only after both people said yes.
export type ConnectedMatch = {
  id: number;
  other_first_name: string;
  shared_tags: string[];
  friend_status: "none" | "request_sent" | "request_received" | "friends"; // decides the friend button
  last_message: ChatMessage | null; // preview line in the chats list
  unread_count: number; // badge
  why_you_might_click: string | null; // one line from the AI judge, when one was used
};

export async function getPendingMatches(loginToken: string): Promise<PendingMatch[]> {
  const answer = await callServer<{ pending_matches: PendingMatch[] }>("/matches/pending", "GET", loginToken);
  return answer.pending_matches;
}

// Send my yes or no. Returns the match status: "pending" (waiting for them), "connected" or "declined".
export async function answerMatch(loginToken: string, matchId: number, answer: "yes" | "no"): Promise<string> {
  const result = await callServer<{ status: string }>(`/matches/${matchId}/answer`, "POST", loginToken, { answer: answer });
  return result.status;
}

export async function getConnectedMatches(loginToken: string): Promise<ConnectedMatch[]> {
  const answer = await callServer<{ connected_matches: ConnectedMatch[] }>("/matches/connected", "GET", loginToken);
  return answer.connected_matches;
}
