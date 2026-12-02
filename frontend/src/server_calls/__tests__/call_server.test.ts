// Checks the one helper every server call goes through: the /v1 prefix, the login header and readable errors.

import { callServer, ServerProblem } from "../call_server"; // the helper under test

const fakeFetch = jest.fn(); // stands in for the network
global.fetch = fakeFetch as unknown as typeof fetch;

function answerWith(status: number, body: object): void {
  fakeFetch.mockResolvedValueOnce({ ok: status < 400, status, json: async () => body });
}

test("requests go to the /v1 API with the login token", async () => {
  answerWith(200, { status: "ok" });
  await callServer("/health", "GET", "secret-token");
  const [address, options] = fakeFetch.mock.calls.at(-1);
  expect(address).toMatch(/\/v1\/health$/);
  expect(options.headers.Authorization).toBe("Bearer secret-token");
});

test("server errors become one readable sentence", async () => {
  answerWith(401, { detail: "Wrong email or password" });
  await expect(callServer("/login", "POST", null, {})).rejects.toEqual({ status: 401, message: "Wrong email or password" });
  answerWith(422, { detail: [{ loc: ["body", "password"], msg: "String should have at least 8 characters" }] });
  await expect(callServer("/signup", "POST", null, {})).rejects.toEqual(
    { status: 422, message: "password: String should have at least 8 characters" });
});

test("no internet is reported as status 0", async () => {
  fakeFetch.mockRejectedValueOnce(new Error("Network request failed"));
  const problem = (await callServer("/health", "GET", null).catch((error: ServerProblem) => error)) as ServerProblem;
  expect(problem.status).toBe(0);
  expect(problem.message).toContain("Cannot reach the server");
});
