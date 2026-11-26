// Keeps the login token in the phone's encrypted storage (iOS Keychain, Android Keystore),
// so the user stays logged in after closing the app.

import * as SecureStore from "expo-secure-store"; // encrypted key and value storage on the phone

const LOGIN_TOKEN_KEY = "tangent_login_token"; // the name the token is saved under

export async function saveLoginToken(loginToken: string): Promise<void> {
  await SecureStore.setItemAsync(LOGIN_TOKEN_KEY, loginToken); // overwrites any older token
}

// Returns the saved token, or null if nobody is logged in on this phone.
export async function readLoginToken(): Promise<string | null> {
  return SecureStore.getItemAsync(LOGIN_TOKEN_KEY);
}

export async function deleteLoginToken(): Promise<void> {
  await SecureStore.deleteItemAsync(LOGIN_TOKEN_KEY); // used when logging out
}
