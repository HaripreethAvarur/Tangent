// POST /signup and POST /login. Both return the login token.

import { callServer } from "./call_server"; // shared request helper

type LoginTokenAnswer = { token: string }; // what both endpoints send back

// Create an account and return its token. Throws a ServerProblem on failure.
export async function signUp(email: string, password: string, firstName: string): Promise<string> {
  const answer = await callServer<LoginTokenAnswer>("/signup", "POST", null, {
    email: email, password: password, first_name: firstName,
  });
  return answer.token;
}

// Log in to an existing account and return a new token. Throws a ServerProblem on failure.
export async function logIn(email: string, password: string): Promise<string> {
  const answer = await callServer<LoginTokenAnswer>("/login", "POST", null, { email: email, password: password });
  return answer.token;
}

// Log out on the server too, so the token stops working everywhere. Failures are ignored: we log out locally anyway.
export async function logOutOnServer(loginToken: string): Promise<void> {
  await callServer<{ logged_out: boolean }>("/logout", "POST", loginToken).catch(() => undefined);
}
