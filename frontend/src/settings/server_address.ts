// Where the backend lives, read from EXPO_PUBLIC_API_URL in frontend/.env.
// Expo copies EXPO_PUBLIC_ variables into the app when it is bundled.

// Fall back to localhost so a missing .env gives a clear error instead of a crash.
export const SERVER_ADDRESS: string = process.env.EXPO_PUBLIC_API_URL ?? "http://localhost:8000";

// The stable API version this app speaks. Every request goes to SERVER_ADDRESS + API_PREFIX + path.
export const API_PREFIX = "/v1";
