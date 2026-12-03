// Checks the shared ChoiceList: screen readers hear radio buttons with the right one checked, and a tap picks a choice.

import { fireEvent, render, screen } from "@testing-library/react-native"; // renders components without a phone

import { ChoiceList } from "../ChoiceList"; // the component under test

const CHOICES = [
  { key: "200", title: "Campus", description: "A short walk away" },
  { key: "1000", title: "Nearby area", description: "More matches" },
];

test("the selected choice is a checked radio button and the others are not", async () => {
  await render(<ChoiceList label="Distance" choices={CHOICES} selectedKey="200" onSelect={jest.fn()} />);
  expect(screen.getByRole("radio", { name: "Campus", checked: true })).toBeTruthy(); // found the way a screen reader finds it
  expect(screen.getByRole("radio", { name: "Nearby area", checked: false })).toBeTruthy();
});

test("a tap picks that choice", async () => {
  const onSelect = jest.fn(); // records calls
  await render(<ChoiceList label="Distance" choices={CHOICES} selectedKey="200" onSelect={onSelect} />);
  await fireEvent.press(screen.getByRole("radio", { name: "Nearby area" }));
  expect(onSelect).toHaveBeenCalledWith("1000");
});
