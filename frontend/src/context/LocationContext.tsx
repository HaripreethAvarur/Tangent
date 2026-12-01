// Discovery: while the app is open and discovery is on, send GPS every 15 seconds. Pausing deletes it on the server.

import * as Location from "expo-location"; // GPS access on the phone
import { createContext, useContext, useEffect, useState } from "react"; // React tools

import { readDiscoverable, saveDiscoverable } from "../saved_login/discoverable_preference"; // remembered switch
import { stopSharingLocation } from "../server_calls/location_calls"; // DELETE /location
import { useAuth } from "./AuthContext"; // the login token
import { useAppIsActive } from "./useAppIsActive"; // stop in the background
import { Coordinates, useLocationLoop } from "./useLocationLoop"; // the 15 second loop

type LocationValue = {
  isDiscoverable: boolean;
  permission: "unknown" | "granted" | "denied";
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
  const [isDiscoverable, setIsDiscoverable] = useState<boolean>(true);
  const [permission, setPermission] = useState<LocationValue["permission"]>("unknown");

  useEffect(() => { // remembered switch and current permission, without asking yet
    readDiscoverable().then(setIsDiscoverable);
    Location.getForegroundPermissionsAsync().then((answer) => setPermission(answer.granted ? "granted" : answer.canAskAgain ? "unknown" : "denied"));
  }, []);

  const { coordinates, lastSentAt, problem } = useLocationLoop(loginToken, isActive && permission === "granted", isDiscoverable);

  const value: LocationValue = {
    isDiscoverable, permission, coordinates, lastSentAt, problem,
    setDiscoverable: async (newValue) => {
      setIsDiscoverable(newValue);
      await saveDiscoverable(newValue);
      if (!newValue) await stopSharingLocation(loginToken).catch(() => undefined); // forget me on the server now
    },
    askPermission: async () => {
      const answer = await Location.requestForegroundPermissionsAsync();
      setPermission(answer.granted ? "granted" : "denied");
    },
  };
  return <LocationContext.Provider value={value}>{children}</LocationContext.Provider>;
}

export function useLocationSharing(): LocationValue {
  return useContext(LocationContext)!; // always inside LocationProvider (see App.tsx)
}
