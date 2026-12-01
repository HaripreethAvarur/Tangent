// The /friends endpoints.

import { callServer } from "./call_server"; // shared request helper

export type Friend = { friendship_id: number; connection_id: number; first_name: string };
export type IncomingFriendRequest = { request_id: number; first_name: string };
export type FriendsOverview = { friends: Friend[]; incoming_requests: IncomingFriendRequest[] };

export async function getFriends(loginToken: string): Promise<FriendsOverview> {
  return callServer<FriendsOverview>("/friends", "GET", loginToken);
}

// Ask a connection to be friends. Returns "request_sent", or "friends" if they had already asked me.
export async function sendFriendRequest(loginToken: string, connectionId: number): Promise<string> {
  const result = await callServer<{ status: string }>("/friends/requests", "POST", loginToken, { connection_id: connectionId });
  return result.status;
}

export async function answerFriendRequest(loginToken: string, requestId: number, answer: "accept" | "decline"): Promise<string> {
  const result = await callServer<{ status: string }>(`/friends/requests/${requestId}/answer`, "POST", loginToken, { answer: answer });
  return result.status;
}

export async function removeFriend(loginToken: string, friendshipId: number): Promise<void> {
  await callServer<{ removed: boolean }>(`/friends/${friendshipId}`, "DELETE", loginToken);
}
