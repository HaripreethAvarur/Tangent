// The /chat endpoints: reading new messages and sending one, inside a connected match.

import { callServer } from "./call_server"; // shared request helper

// One message as the server sends it. sent_by_me says which side of the chat it goes on.
export type ChatMessage = { id: number; text: string; sent_by_me: boolean; created_at: string };

export const MAX_MESSAGE_CHARACTERS = 500; // same limit as the server

// Messages newer than afterId (0 means from the start), oldest first.
export async function getChatMessages(loginToken: string, matchId: number, afterId: number): Promise<ChatMessage[]> {
  const answer = await callServer<{ messages: ChatMessage[] }>(`/chat/${matchId}/messages?after_id=${afterId}`, "GET", loginToken);
  return answer.messages;
}

// Send one message. Returns it as saved, with its id, so it can be shown straight away.
export async function sendChatMessage(loginToken: string, matchId: number, text: string): Promise<ChatMessage> {
  return callServer<ChatMessage>(`/chat/${matchId}/messages`, "POST", loginToken, { text: text });
}
