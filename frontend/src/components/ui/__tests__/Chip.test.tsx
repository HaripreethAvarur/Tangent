// Checks interest chips: tappable chips act like checkboxes; plain chips are just labels.

import { fireEvent, render, screen } from "@testing-library/react-native"; // renders components without a phone

import { iconForTag } from "../../../theme/tag_icons"; // icon lookup
import { Chip } from "../Chip"; // the component under test

test("a tappable chip is a checkbox that reports taps", async () => {
  const onPress = jest.fn();
  await render(<Chip tag="music" isChosen onPress={onPress} />);
  const chip = screen.getByRole("checkbox", { name: "music" });
  expect(chip.props.accessibilityState).toEqual(expect.objectContaining({ checked: true }));
  await fireEvent.press(chip);
  expect(onPress).toHaveBeenCalledTimes(1);
});

test("every tag has an icon, including tags a community adds", async () => {
  expect(iconForTag("music")).toBe("musical-notes-outline");
  expect(iconForTag("Motion planning")).toBe("pricetag-outline"); // a custom tag still gets a sensible icon
});
