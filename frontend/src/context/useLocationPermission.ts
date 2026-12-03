// Location permission: checked whenever the app comes to the front (for example back from Settings), and asked on request.

import * as Location from "expo-location"; // GPS access on the phone
import { useEffect, useState } from "react"; // React tools

export type Permission = "unknown" | "granted" | "denied"; // unknown means we may still ask

function permissionOf(answer: Location.LocationPermissionResponse): Permission {
  return answer.granted ? "granted" : answer.canAskAgain ? "unknown" : "denied"; // denied: only Settings can change it
}

export function useLocationPermission(isActive: boolean, onProblem: (message: string) => void) {
  const [permission, setPermission] = useState<Permission>("unknown");

  useEffect(() => {
    if (!isActive) return; // check again each time the app returns to the front
    let cancelled = false;
    void Location.getForegroundPermissionsAsync().then((answer) => {
      if (!cancelled) setPermission(permissionOf(answer));
    }).catch(() => undefined); // a failed check keeps the last known answer
    return () => { cancelled = true; };
  }, [isActive]);

  async function askPermission(): Promise<void> { // shows the phone's own permission prompt
    try {
      setPermission(permissionOf(await Location.requestForegroundPermissionsAsync()));
    } catch {
      onProblem("Couldn't request location access. Try again.");
    }
  }
  return { permission, askPermission };
}
