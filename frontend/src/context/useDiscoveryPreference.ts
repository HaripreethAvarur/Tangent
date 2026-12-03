// The discovery switch: loads the remembered choice once, and keeps live copies in refs so a pause wins at once.

import { useEffect, useRef, useState } from "react"; // React tools

import { readDiscoverable } from "../saved_login/discoverable_preference"; // remembered switch

export function useDiscoveryPreference() {
  const [isDiscoverable, setIsDiscoverable] = useState(false); // paused until the saved choice has loaded
  const [isChangingDiscovery, setIsChangingDiscovery] = useState(true); // switch locked while loading or changing
  const [hasLoadedPreference, setHasLoadedPreference] = useState(false); // false only at launch, before the saved choice is read
  const [preferenceProblem, setPreferenceProblem] = useState<string | null>(null); // a readable message, or none
  const sharingEnabled = useRef(false); // read by the location loop right before each send
  const changing = useRef(true); // blocks a second tap while a change is still running

  useEffect(() => {
    let cancelled = false; // ignore the answer if the app closed meanwhile
    void readDiscoverable().then((enabled) => {
      if (cancelled) return;
      sharingEnabled.current = enabled;
      setIsDiscoverable(enabled);
    }).catch(() => {
      if (!cancelled) setPreferenceProblem("Couldn't load your discovery preference. Discovery is paused.");
    }).finally(() => {
      if (cancelled) return;
      changing.current = false; // the switch can be used now
      setHasLoadedPreference(true);
      setIsChangingDiscovery(false);
    });
    return () => { cancelled = true; };
  }, []);

  return { hasLoadedPreference, isDiscoverable, setIsDiscoverable, isChangingDiscovery, setIsChangingDiscovery, preferenceProblem, setPreferenceProblem, sharingEnabled, changing };
}

export type DiscoveryPreference = ReturnType<typeof useDiscoveryPreference>; // what change_discovery.ts works with
