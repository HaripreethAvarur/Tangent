// True while the app is on screen, false when it is in the background. Timers use it to stop and save battery.

import { useEffect, useState } from "react"; // React tools
import { AppState } from "react-native"; // tells us when the app goes to the background and back

export function useAppIsActive(): boolean {
  const [isActive, setIsActive] = useState<boolean>(AppState.currentState === "active");
  useEffect(() => {
    const subscription = AppState.addEventListener("change", (state) => setIsActive(state === "active"));
    return () => subscription.remove(); // stop listening when no longer needed
  }, []);
  return isActive;
}
