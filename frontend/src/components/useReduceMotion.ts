// True when the phone's "reduce motion" accessibility setting is on, so animations can stay still.

import { useEffect, useState } from "react"; // React tools
import { AccessibilityInfo } from "react-native"; // the phone's accessibility settings

export function useReduceMotion(): boolean {
  const [reduceMotion, setReduceMotion] = useState<boolean>(false);
  useEffect(() => {
    AccessibilityInfo.isReduceMotionEnabled().then(setReduceMotion); // the setting right now
    const subscription = AccessibilityInfo.addEventListener("reduceMotionChanged", setReduceMotion); // and when it changes
    return () => subscription.remove();
  }, []);
  return reduceMotion;
}
