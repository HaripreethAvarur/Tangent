// Discovery: while the app is open and discovery is on, send GPS every 15 seconds. Pausing deletes it on the server.

import { createContext, useContext, useRef } from "react"; // React tools

import { useAuth } from "./AuthContext"; // the login token
import { changeDiscovery } from "./change_discovery"; // the switch, on or off
import { useAppIsActive } from "./useAppIsActive"; // stop in the background
import { useDiscoveryPreference } from "./useDiscoveryPreference"; // remembered switch
import { Coordinates, useLocationLoop } from "./useLocationLoop"; // the 15 second loop
import { Permission, useLocationPermission } from "./useLocationPermission"; // may we use GPS

type LocationValue = {
  hasLoadedPreference: boolean; // false for a moment at launch
  isDiscoverable: boolean;
  isChangingDiscovery: boolean; // true while the switch is loading or saving
  permission: Permission;
  coordinates: Coordinates | null; // last GPS reading, used for the city too
  lastSentAt: Date | null;
  problem: string | null;
  setDiscoverable: (newValue: boolean) => Promise<void>;
  askPermission: () => Promise<void>;
};

const LocationContext = createContext<LocationValue | null>(null);

export function LocationProvider({ children }: { children: React.ReactNode }) {
  const { loginToken } = useAuth();
  const isActive = useAppIsActive();
  const preference = useDiscoveryPreference();
  const { permission, askPermission } = useLocationPermission(isActive, preference.setPreferenceProblem);
  const upload = useRef<Promise<void> | null>(null); // the send in flight, so a pause can wait for it

  const { coordinates, lastSentAt, problem, resetStatus } = useLocationLoop(
    loginToken, isActive && permission === "granted", preference.isDiscoverable, upload, preference.sharingEnabled,
  );

  const value: LocationValue = {
    hasLoadedPreference: preference.hasLoadedPreference, isDiscoverable: preference.isDiscoverable, isChangingDiscovery: preference.isChangingDiscovery, permission, coordinates, lastSentAt,
    problem: preference.preferenceProblem ?? (preference.isDiscoverable ? problem : null), // send errors matter only while discoverable
    setDiscoverable: (newValue) => changeDiscovery(newValue, { ...preference, loginToken, upload, resetStatus }),
    askPermission,
  };
  return <LocationContext.Provider value={value}>{children}</LocationContext.Provider>;
}

export function useLocationSharing(): LocationValue {
  return useContext(LocationContext)!; // always inside LocationProvider (see App.tsx)
}
