// Checks the quiet hours time picker: half-hour steps that wrap around midnight.

import { fireEvent, render, screen } from "@testing-library/react-native"; // renders components without a phone

import { HourStepper } from "../HourStepper"; // the component under test

test("shows the time and steps half an hour, wrapping around midnight", async () => {
  const onChange = jest.fn();
  await render(<HourStepper label="From" minute={23 * 60 + 30} onChange={onChange} />);
  expect(screen.getByText("23:30")).toBeTruthy();
  await fireEvent.press(screen.getByRole("button", { name: "From later" }));
  expect(onChange).toHaveBeenLastCalledWith(0); // 23:30 + 30 minutes is 00:00
  await fireEvent.press(screen.getByRole("button", { name: "From earlier" }));
  expect(onChange).toHaveBeenLastCalledWith(23 * 60); // 23:30 - 30 minutes is 23:00
});
