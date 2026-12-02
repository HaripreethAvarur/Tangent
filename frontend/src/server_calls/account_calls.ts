// People control their own data: download it, delete the account, and find the server's source code.

import { callServer } from "./call_server"; // shared request helper

// Everything the server keeps about me, as plain data.
export async function exportMyData(loginToken: string): Promise<object> {
  return callServer<object>("/account/export", "GET", loginToken);
}

// Deletes the account and everything it owns. Email and password are asked again on purpose.
export async function deleteMyAccount(loginToken: string, email: string, password: string): Promise<void> {
  await callServer<{ deleted: boolean }>("/account/delete", "POST", loginToken, { email: email, password: password });
}

// Where this server's source code lives (the AGPL asks hosted copies to offer it).
export async function getSourceCode(): Promise<{ source_code_url: string; license: string }> {
  return callServer<{ source_code_url: string; license: string }>("/source", "GET", null);
}
