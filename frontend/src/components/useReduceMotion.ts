// True when the phone's "reduce motion" accessibility setting is on, so animations can stay still.

import { useEffect, useState } from "react"; // React tools
import { AccessibilityInfo } from "react-native"; // the phone's accessibility settings

export function useReduceMotion(): boolean {
  const [reduceMotion, setReduceMotion] = useState<boolean>(false);
  useEffect(() => {
    let current = true; // ignore the answer after the screen is gone
    void AccessibilityInfo.isReduceMotionEnabled().then((enabled) => {
      if (current) setReduceMotion(enabled);
    }).catch(() => undefined); // the setting right now; motion stays on if unknown
    const subscription = AccessibilityInfo.addEventListener("reduceMotionChanged", setReduceMotion); // and when it changes
    return () => { current = false; subscription.remove(); };
  }, []);
  return reduceMotion;
}
