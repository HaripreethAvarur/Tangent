// GET /interest-tags, GET /profile and PUT /profile.

import { callServer } from "./call_server"; // shared request helper

// The logged-in user's own profile, exactly as the server sends it.
export type Profile = { first_name: string; email: string; interest_tags: string[] };

// Every tag the user may choose from.
export async function getInterestTags(loginToken: string): Promise<string[]> {
  const answer = await callServer<{ interest_tags: string[] }>("/interest-tags", "GET", loginToken);
  return answer.interest_tags;
}

// My own profile.
export async function getProfile(loginToken: string): Promise<Profile> {
  return callServer<Profile>("/profile", "GET", loginToken);
}

// Save a new first name and tag list, and get the updated profile back.
export async function updateProfile(loginToken: string, firstName: string, interestTags: string[]): Promise<Profile> {
  return callServer<Profile>("/profile", "PUT", loginToken, { first_name: firstName, interest_tags: interestTags });
}
