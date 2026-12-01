// The /travel endpoints. Only a city name is ever sent, never GPS.

import { callServer } from "./call_server"; // shared request helper
import { Friend } from "./friend_calls"; // friends found in my city

export type TravelSettings = { travelling: boolean; visible_to_visiting_friends: boolean };
export type FriendsHere = { city_label: string | null; friends: Friend[] };
export type City = { city: string; region: string; country: string };

export async function getTravelSettings(loginToken: string): Promise<TravelSettings> {
  return callServer<TravelSettings>("/travel/settings", "GET", loginToken);
}

export async function saveTravelSettings(loginToken: string, settings: TravelSettings): Promise<TravelSettings> {
  return callServer<TravelSettings>("/travel/settings", "PUT", loginToken, settings);
}

// Tell the server my city (only allowed with a switch on). Answers with friends here if I am travelling.
export async function reportCity(loginToken: string, city: City): Promise<FriendsHere> {
  return callServer<FriendsHere>("/travel/city", "POST", loginToken, city);
}

export async function getFriendsHere(loginToken: string): Promise<FriendsHere> {
  return callServer<FriendsHere>("/travel/friends-here", "GET", loginToken);
}
