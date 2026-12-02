// Checks the chats list: the empty state, message previews, unread badges and newest-first order.

import { render, screen } from "@testing-library/react-native"; // renders components without a phone

import { ConnectedMatch } from "../../../server_calls/match_calls"; // the data shape
import { ChatsList } from "../ChatsList"; // the component under test

function connection(id: number, name: string, lastMessage: ConnectedMatch["last_message"], unread = 0): ConnectedMatch {
  return { id, other_first_name: name, shared_tags: ["music"], friend_status: "none", last_message: lastMessage, unread_count: unread, why_you_might_click: null };
}

const message = (id: number, text: string, mine: boolean) => ({ id, text, sent_by_me: mine, created_at: "2026-12-01T18:04:05Z" });

test("no connections shows a friendly empty state", async () => {
  await render(<ChatsList connections={[]} onOpen={jest.fn()} onDiscover={jest.fn()} />);
  expect(screen.getByText("No connections yet")).toBeTruthy();
});

test("previews, unread badges and the newest conversation first", async () => {
  await render(<ChatsList onOpen={jest.fn()} onDiscover={jest.fn()} connections={[
    connection(1, "Sam", message(5, "see you soon", true)),
    connection(2, "Ava", message(9, "coffee?", false), 2),
    connection(3, "Ben", null),
  ]} />);
  expect(screen.getByText("You: see you soon")).toBeTruthy(); // my own last message
  expect(screen.getByText("You both like music. Say hi!")).toBeTruthy(); // nobody wrote yet
  expect(screen.getByText("2")).toBeTruthy(); // Ava's unread badge
  const names = screen.getAllByRole("button").map((row) => row.props.accessibilityLabel.split(",")[0]);
  expect(names).toEqual(["Ava", "Sam", "Ben"]); // newest message first, silent chats last
});
