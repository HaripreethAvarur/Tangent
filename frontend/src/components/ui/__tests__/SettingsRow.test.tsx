// Checks the shared SettingsRow: screen readers hear the title and subtitle, and a tap calls onPress.

import { fireEvent, render, screen } from "@testing-library/react-native"; // renders components without a phone

import { SettingsRow } from "../SettingsRow"; // the component under test

test("a tap calls onPress", async () => {
  const onPress = jest.fn(); // records calls
  await render(<SettingsRow icon="download-outline" title="Download my data" subtitle="As a file" onPress={onPress} />);
  await fireEvent.press(screen.getByRole("button", { name: "Download my data, As a file" })); // found the way a screen reader finds it
  expect(onPress).toHaveBeenCalledTimes(1);
});

test("without a subtitle, screen readers hear just the title", async () => {
  await render(<SettingsRow icon="trash-outline" title="Delete my account" isDanger onPress={jest.fn()} />);
  expect(screen.getByRole("button", { name: "Delete my account" })).toBeTruthy();
});
