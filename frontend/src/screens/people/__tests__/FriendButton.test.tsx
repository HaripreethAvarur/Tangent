// Checks the friend button in a chat shows the right action for every friendship state.

import { render, screen } from "@testing-library/react-native"; // renders components without a phone

import { FriendButton } from "../FriendButton"; // the component under test

test.each([
  ["none", "Add friend"],
  ["request_sent", "Requested"],
  ["request_received", "Accept"],
  ["friends", "Friends"],
] as const)("status %s shows %s", async (status, label) => {
  await render(<FriendButton status={status} onAsk={jest.fn()} />);
  expect(screen.getByText(label)).toBeTruthy();
});
