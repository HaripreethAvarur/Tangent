// Discovery switch tests: pausing must never send a late GPS reading, and must delete the server copy after any send in flight.

import { act, renderHook } from "@testing-library/react-native";
import * as Location from "expo-location";

import { readDiscoverable, saveDiscoverable } from "../../saved_login/discoverable_preference";
import { sendLocationToServer, stopSharingLocation } from "../../server_calls/location_calls";
import { LocationProvider, useLocationSharing } from "../LocationContext";

jest.mock("../AuthContext", () => ({ useAuth: () => ({ loginToken: "token" }) }));
jest.mock("../useAppIsActive", () => ({ useAppIsActive: () => true }));
jest.mock("expo-location", () => ({
  Accuracy: { High: 4 },
  getForegroundPermissionsAsync: jest.fn(),
  getCurrentPositionAsync: jest.fn(),
}));
jest.mock("../../saved_login/discoverable_preference");
jest.mock("../../server_calls/location_calls");

const position = { coords: { latitude: 10, longitude: 20 } } as Location.LocationObject; // one fake GPS reading

function deferred<T>() { // a promise the test resolves by hand, to control timing
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((done) => { resolve = done; });
  return { promise, resolve };
}

beforeEach(() => {
  jest.resetAllMocks();
  jest.mocked(readDiscoverable).mockResolvedValue(true);
  jest.mocked(saveDiscoverable).mockResolvedValue(undefined);
  jest.mocked(Location.getForegroundPermissionsAsync).mockResolvedValue({ granted: true } as Location.LocationPermissionResponse);
  jest.mocked(sendLocationToServer).mockResolvedValue(undefined);
  jest.mocked(stopSharingLocation).mockResolvedValue(undefined);
});

test("pausing skips an upload when GPS returns after the switch is turned off", async () => {
  const reading = deferred<Location.LocationObject>();
  jest.mocked(Location.getCurrentPositionAsync).mockReturnValue(reading.promise);
  const { result } = await renderHook(useLocationSharing, { wrapper: LocationProvider });
  expect(Location.getCurrentPositionAsync).toHaveBeenCalled();

  await act(async () => result.current.setDiscoverable(false));
  await act(async () => { reading.resolve(position); });

  expect(stopSharingLocation).toHaveBeenCalledWith("token");
  expect(sendLocationToServer).not.toHaveBeenCalled();
  expect(result.current.lastSentAt).toBeNull();
});

test("pausing waits for an upload already sent before deleting the server copy", async () => {
  const upload = deferred<void>();
  jest.mocked(Location.getCurrentPositionAsync).mockResolvedValue(position);
  jest.mocked(sendLocationToServer).mockReturnValue(upload.promise);
  const { result } = await renderHook(useLocationSharing, { wrapper: LocationProvider });
  expect(sendLocationToServer).toHaveBeenCalledWith("token", 10, 20);
  expect(result.current.lastSentAt).toBeNull();

  let pause: Promise<void> | undefined;
  await act(async () => { pause = result.current.setDiscoverable(false); });
  expect(stopSharingLocation).not.toHaveBeenCalled();
  await act(async () => {
    upload.resolve(undefined);
    await pause;
  });

  expect(stopSharingLocation).toHaveBeenCalledWith("token");
  expect(result.current.lastSentAt).toBeNull();
});
