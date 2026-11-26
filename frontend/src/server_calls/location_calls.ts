// POST /location: tells the backend where this phone is, as the logged-in user.

import { callServer } from "./call_server"; // shared request helper

// Sends one position. Throws a ServerProblem if the server did not save it.
export async function sendLocationToServer(loginToken: string, latitude: number, longitude: number): Promise<void> {
  await callServer<{ saved: boolean }>("/location", "POST", loginToken, { latitude: latitude, longitude: longitude });
}
