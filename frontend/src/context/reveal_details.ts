// When a new connection appears, load its first name and shared interests for the reveal sheet.

import { ConnectedMatch, getConnectedMatches } from "../server_calls/match_calls"; // GET /matches/connected

export async function revealDetails(loginToken: string, brandNewId: number, knownConnectionIds: Set<number>): Promise<ConnectedMatch | null> {
  const connections = await getConnectedMatches(loginToken).catch(() => null); // a failed load is not the end
  if (!connections) {
    knownConnectionIds.delete(brandNewId); // forget it, so the next check tries the reveal again
    return null;
  }
  return connections.find((connection) => connection.id === brandNewId) ?? null; // null if it vanished meanwhile
}
