// One sheet at a time: a second buzz never covers the first; it appears after the first is closed, and never twice.

import { act, renderHook } from "@testing-library/react-native";

import { PendingMatch } from "../../server_calls/match_calls";
import { useMatchSheets } from "../useMatchSheets";

const buzz = (id: number): PendingMatch => ({ id, distance_bucket: "within 50 m", number_of_shared_tags: 1, matched_by: "interests" });

test("a second buzz waits until the first is closed", async () => {
  const { result } = await renderHook(useMatchSheets);
  await act(async () => result.current.offerBuzzes([buzz(1), buzz(2)]));
  expect(result.current.currentBuzz?.id).toBe(1);
  await act(async () => result.current.offerBuzzes([buzz(1), buzz(2)])); // the next check, 5 seconds later
  expect(result.current.currentBuzz?.id).toBe(1); // still the one being answered
  await act(async () => result.current.closeBuzz());
  await act(async () => result.current.offerBuzzes([buzz(1), buzz(2)]));
  expect(result.current.currentBuzz?.id).toBe(2);
  await act(async () => result.current.closeBuzz());
  await act(async () => result.current.offerBuzzes([buzz(1), buzz(2)]));
  expect(result.current.currentBuzz).toBeNull(); // each buzz pops up only once
});
