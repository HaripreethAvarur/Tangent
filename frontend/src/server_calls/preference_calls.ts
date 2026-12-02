// GET and PUT /preferences: discovery distance and quiet hours.

import { callServer } from "./call_server"; // shared request helper

export type MatchingPreferences = {
  radius_meters: number; // 200 (campus) or 1000 (neighbourhood)
  quiet_hours_enabled: boolean;
  quiet_start_minute: number; // minutes after local midnight
  quiet_end_minute: number;
  utc_offset_minutes: number; // the phone's time zone
};

export async function getPreferences(loginToken: string): Promise<MatchingPreferences> {
  return callServer<MatchingPreferences>("/preferences", "GET", loginToken);
}

export async function savePreferences(loginToken: string, preferences: MatchingPreferences): Promise<MatchingPreferences> {
  return callServer<MatchingPreferences>("/preferences", "PUT", loginToken, preferences);
}
