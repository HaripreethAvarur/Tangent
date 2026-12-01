// GET and POST /chat/{match_id}/messages.

import { callServer } from "./call_server"; // shared request helper

// One message as the server sends it. created_at is text like "2026-11-30T18:04:05Z".
export type ChatMessage = { id: number; text: string; sent_by_me: boolean; created_at: string };

// Messages newer than afterId, oldest first. afterId 0 gives the whole chat.
export async function getMessages(loginToken: string, matchId: number, afterId: number): Promise<ChatMessage[]> {
  const answer = await callServer<{ messages: ChatMessage[] }>(`/chat/${matchId}/messages?after_id=${afterId}`, "GET", loginToken);
  return answer.messages;
}

// Send one message (1 to 500 characters). Throws a ServerProblem on failure.
export async function sendMessage(loginToken: string, matchId: number, text: string): Promise<ChatMessage> {
  return callServer<ChatMessage>(`/chat/${matchId}/messages`, "POST", loginToken, { text: text });
}
