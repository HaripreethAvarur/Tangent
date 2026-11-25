// Calls GET /health on the backend to check that the phone can reach the server.

import { SERVER_ADDRESS } from "../settings/server_address"; // base URL of the backend

// Returns "Server is ok" on success, or a readable error message otherwise.
export async function checkServerHealth(): Promise<string> {
  try {
    const response = await fetch(`${SERVER_ADDRESS}/health`); // ask the server
    if (!response.ok) {
      return `Server answered with status ${response.status}`; // reached it, but something failed
    }
    const body: { status: string } = await response.json(); // read the JSON answer
    return body.status === "ok" ? "Server is ok" : `Unexpected answer: ${body.status}`;
  } catch (networkError) {
    // fetch throws when the phone cannot reach the address at all
    return `Cannot reach ${SERVER_ADDRESS}: ${String(networkError)}`;
  }
}
