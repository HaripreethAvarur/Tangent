// The /events endpoints (conference mode).

import { callServer } from "./call_server"; // shared request helper

// What attendees may know about an event: never who else is there, only how many.
export type TangentEvent = { id: number; name: string; join_code: string; ends_at: string; attendee_count: number;
  is_online: boolean }; // online: attendees match wherever they are

export async function getCurrentEvent(loginToken: string): Promise<TangentEvent | null> {
  const result = await callServer<{ event: TangentEvent | null }>("/events/current", "GET", loginToken);
  return result.event;
}

export async function createEvent(loginToken: string, name: string, durationDays: number, isOnline: boolean): Promise<TangentEvent> {
  return callServer<TangentEvent>("/events", "POST", loginToken, { name: name, duration_days: durationDays, is_online: isOnline });
}

export async function joinEvent(loginToken: string, joinCode: string): Promise<TangentEvent> {
  return callServer<TangentEvent>("/events/join", "POST", loginToken, { join_code: joinCode });
}

export async function leaveEvent(loginToken: string): Promise<void> {
  await callServer<{ left: boolean }>("/events/leave", "POST", loginToken);
}
