// Turns anything thrown by a server call (or by the phone) into one readable sentence.

import { ServerProblem } from "./call_server"; // the shape our server calls throw

export function problemMessage(error: unknown): string {
  return (error as ServerProblem)?.message ?? String(error); // our message if there is one, else the raw error
}
