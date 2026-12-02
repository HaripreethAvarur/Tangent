// The /safety endpoints: block, report, see who I blocked, unblock.

import { callServer } from "./call_server"; // shared request helper

export type BlockedPerson = { block_id: number; first_name: string };
export type SafetyOverview = { blocked: BlockedPerson[]; report_reasons: string[] };

export async function getSafetyOverview(loginToken: string): Promise<SafetyOverview> {
  return callServer<SafetyOverview>("/safety", "GET", loginToken);
}

// Block the other person of a connection: no more matches, chat or friendship, for either side.
export async function blockConnection(loginToken: string, connectionId: number): Promise<void> {
  await callServer<{ blocked: boolean }>("/safety/block", "POST", loginToken, { connection_id: connectionId });
}

// Report to the maintainers; the person is blocked at the same time.
export async function reportConnection(loginToken: string, connectionId: number, reason: string, details: string): Promise<void> {
  await callServer<{ reported: boolean }>("/safety/report", "POST", loginToken, { connection_id: connectionId, reason: reason, details: details });
}

export async function unblock(loginToken: string, blockId: number): Promise<void> {
  await callServer<{ unblocked: boolean }>(`/safety/blocks/${blockId}`, "DELETE", loginToken);
}
