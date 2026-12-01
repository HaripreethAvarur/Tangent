// Remembers whether the user paused discovery, so it stays paused after restarting the app.

import * as SecureStore from "expo-secure-store"; // small key and value storage on the phone

const DISCOVERABLE_KEY = "tangent_discoverable"; // "yes" or "no"

export async function readDiscoverable(): Promise<boolean> {
  return (await SecureStore.getItemAsync(DISCOVERABLE_KEY)) !== "no"; // discoverable unless paused before
}

export async function saveDiscoverable(isDiscoverable: boolean): Promise<void> {
  await SecureStore.setItemAsync(DISCOVERABLE_KEY, isDiscoverable ? "yes" : "no");
}
