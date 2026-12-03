// One check every 5 seconds (GET /updates) drives the buzz popup, the reveal popup and the badges.

import * as Haptics from "expo-haptics"; // celebratory feel
import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react"; // React tools

import { ConnectedMatch, PendingMatch } from "../server_calls/match_calls"; // match shapes
import { getUpdates, Updates } from "../server_calls/updates_calls"; // GET /updates
import { useAuth } from "./AuthContext"; // the login token
import { revealDetails } from "./reveal_details"; // name and tags for the reveal
import { useAppIsActive } from "./useAppIsActive"; // stop in the background
import { useMatchSheets } from "./useMatchSheets"; // buzz and reveal, one at a time

const CHECK_EVERY_MILLISECONDS = 5_000; // 5 seconds while the app is open

type UpdatesValue = {
  updates: Updates | null; // badges and event name
  currentBuzz: PendingMatch | null; // shown in the buzz sheet
  newConnection: ConnectedMatch | null; // shown in the reveal sheet
  closeBuzz: () => void;
  closeReveal: () => void;
  checkNow: () => Promise<void>; // after an action, refresh straight away
};

const UpdatesContext = createContext<UpdatesValue | null>(null);

export function UpdatesProvider({ children }: { children: React.ReactNode }) {
  const { loginToken } = useAuth();
  const isActive = useAppIsActive();
  const [updates, setUpdates] = useState<Updates | null>(null);
  const { currentBuzz, newConnection, offerBuzzes, showReveal, closeBuzz, closeReveal } = useMatchSheets();
  const knownConnectionIds = useRef<Set<number> | null>(null); // null until the first check

  const checkNow = useCallback(async (): Promise<void> => {
    const latest = await getUpdates(loginToken).catch(() => null); // a missed check is fine
    if (!latest) return;
    setUpdates(latest);
    offerBuzzes(latest.pending_matches); // pops the next one, unless a sheet is already on screen
    const isFirstCheck = knownConnectionIds.current === null; // connections from before are not news
    const brandNewId = latest.connection_ids.find((id) => !isFirstCheck && !knownConnectionIds.current!.has(id));
    knownConnectionIds.current = new Set(latest.connection_ids);
    if (brandNewId !== undefined) {
      const details = await revealDetails(loginToken, brandNewId, knownConnectionIds.current);
      if (!details) return; // nothing to show yet; a failed load is retried on the next check
      void Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => undefined); // haptics can fail quietly
      showReveal(details);
    }
  }, [loginToken, offerBuzzes, showReveal]);

  useEffect(() => {
    if (!loginToken || !isActive) return; // nothing to check, or app in the background
    // checkNow only sets state after its network call returns, never synchronously, so this is safe.
    checkNow(); // eslint-disable-line react-hooks/set-state-in-effect
    const timerId = setInterval(checkNow, CHECK_EVERY_MILLISECONDS);
    return () => clearInterval(timerId);
  }, [loginToken, isActive, checkNow]);

  const value = { updates, currentBuzz, newConnection, checkNow, closeBuzz, closeReveal };
  return <UpdatesContext.Provider value={value}>{children}</UpdatesContext.Provider>;
}

export function useUpdates(): UpdatesValue {
  return useContext(UpdatesContext)!; // always inside UpdatesProvider (see App.tsx)
}
