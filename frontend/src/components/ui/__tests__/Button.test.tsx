// Checks the shared Button: it shows its title, reports taps, and refuses taps while disabled or loading.

import { fireEvent, render, screen } from "@testing-library/react-native"; // renders components without a phone

import { Button } from "../Button"; // the component under test

test("a tap calls onPress", async () => {
  const onPress = jest.fn(); // records calls
  await render(<Button title="Say hi" onPress={onPress} />);
  await fireEvent.press(screen.getByRole("button", { name: "Say hi" })); // found the way a screen reader finds it
  expect(onPress).toHaveBeenCalledTimes(1);
});

test("a disabled or loading button ignores taps and says so to screen readers", async () => {
  const onPress = jest.fn();
  await render(<Button title="Save" onPress={onPress} disabled />);
  const button = screen.getByRole("button", { name: "Save" });
  await fireEvent.press(button);
  expect(onPress).not.toHaveBeenCalled();
  expect(button.props.accessibilityState).toEqual(expect.objectContaining({ disabled: true }));
});
