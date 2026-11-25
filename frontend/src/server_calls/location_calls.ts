// Calls POST /location to tell the backend where this phone is.

import { SERVER_ADDRESS } from "../settings/server_address"; // base URL of the backend

// Sends one position. Throws an Error with a readable message if the server did not save it.
export async function sendLocationToServer(userId: number, latitude: number, longitude: number): Promise<void> {
  const response = await fetch(`${SERVER_ADDRESS}/location`, {
    method: "POST", // we are sending data, not just reading
    headers: { "Content-Type": "application/json" }, // the body below is JSON
    body: JSON.stringify({ user_id: userId, latitude: latitude, longitude: longitude }),
  });
  if (!response.ok) {
    throw new Error(`Server answered with status ${response.status}`); // reached it, but it refused
  }
}
