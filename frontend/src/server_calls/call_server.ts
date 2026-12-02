// The one place that talks to the backend. Every other server_calls file goes through callServer.

import { API_PREFIX, SERVER_ADDRESS } from "../settings/server_address"; // base URL of the backend and API version

// What gets thrown when a call fails. status 0 means the server could not be reached at all.
export type ServerProblem = { status: number; message: string };

// Turn FastAPI's error body into one readable sentence.
function readableErrorMessage(responseBody: any, status: number): string {
  const detail = responseBody?.detail; // FastAPI puts the reason in "detail"
  if (typeof detail === "string") return detail; // our own messages, for example "Wrong email or password"
  if (Array.isArray(detail) && detail[0]?.msg) {
    const fieldName = detail[0].loc?.[detail[0].loc.length - 1] ?? "input"; // which field was wrong
    return `${fieldName}: ${detail[0].msg}`; // for example "password: String should have at least 8 characters"
  }
  return `Server answered with status ${status}`;
}

// Send one request and return the JSON answer, or throw a ServerProblem.
export async function callServer<ResponseBody>(
  path: string, method: "GET" | "POST" | "PUT" | "DELETE", loginToken: string | null, body?: object,
): Promise<ResponseBody> {
  const headers: Record<string, string> = { "Content-Type": "application/json" }; // we send JSON
  if (loginToken) headers.Authorization = `Bearer ${loginToken}`; // proves who we are
  let response: Response;
  try {
    response = await fetch(`${SERVER_ADDRESS}${API_PREFIX}${path}`, { method, headers, body: body ? JSON.stringify(body) : undefined });
  } catch {
    const problem: ServerProblem = { status: 0, message: `Cannot reach the server at ${SERVER_ADDRESS}` };
    throw problem; // no internet, wrong address, or the server is down
  }
  const responseBody = await response.json().catch(() => null); // some errors have no JSON body
  if (!response.ok) {
    const problem: ServerProblem = { status: response.status, message: readableErrorMessage(responseBody, response.status) };
    throw problem;
  }
  return responseBody as ResponseBody;
}
