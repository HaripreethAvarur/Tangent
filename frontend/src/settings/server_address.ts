// Where the backend lives, read from EXPO_PUBLIC_API_URL in frontend/.env.
// Expo copies EXPO_PUBLIC_ variables into the app when it is bundled.

// Fall back to localhost so a missing .env gives a clear error instead of a crash.
export const SERVER_ADDRESS: string = process.env.EXPO_PUBLIC_API_URL ?? "http://localhost:8000";
