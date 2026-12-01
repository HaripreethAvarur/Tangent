// GET /updates: the one small request the app makes every few seconds.

import { callServer } from "./call_server"; // shared request helper
import { PendingMatch } from "./match_calls"; // anonymous buzz details

export type Updates = {
  pending_matches: PendingMatch[]; // buzzes waiting for my answer
  connection_ids: number[]; // a new id here means a new connection to reveal
  unread_message_count: number; // Chats badge
  incoming_friend_request_count: number; // Friends badge
  event_name: string | null; // the event I am in, or null for campus mode
};

export async function getUpdates(loginToken: string): Promise<Updates> {
  return callServer<Updates>("/updates", "GET", loginToken);
}
