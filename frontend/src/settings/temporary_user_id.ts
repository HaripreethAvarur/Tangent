// A random user id picked each time the app opens, so two phones do not overwrite each other.
// Milestone 2 replaces this with the real logged-in user.

// A whole number between 1 and 1,000,000.
export const TEMPORARY_USER_ID: number = Math.floor(Math.random() * 1_000_000) + 1;
