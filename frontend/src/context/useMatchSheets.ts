// The buzz and reveal sheets, one at a time: a new buzz waits until the sheet on screen is closed,
// so several buzzes at once (for example at an event) never cover one the person is still answering.

import { useCallback, useRef, useState } from "react"; // React tools
import { Vibration } from "react-native"; // the buzz

import { ConnectedMatch, PendingMatch } from "../server_calls/match_calls"; // match shapes

const BUZZ_PATTERN = [0, 350, 150, 350]; // buzz, pause, buzz

export function useMatchSheets() {
  const [currentBuzz, setCurrentBuzz] = useState<PendingMatch | null>(null); // shown in the buzz sheet
  const [newConnection, setNewConnection] = useState<ConnectedMatch | null>(null); // shown in the reveal sheet
  const seenBuzzIds = useRef<Set<number>>(new Set()); // each buzz pops up once
  const isSheetOpen = useRef(false); // a buzz or a reveal is on screen right now

  const offerBuzzes = useCallback((pending: PendingMatch[]): void => {
    if (isSheetOpen.current) return; // the next buzz waits its turn
    const freshBuzz = pending.find((match) => !seenBuzzIds.current.has(match.id)); // oldest not shown yet
    if (!freshBuzz) return;
    seenBuzzIds.current.add(freshBuzz.id);
    isSheetOpen.current = true;
    Vibration.vibrate(BUZZ_PATTERN);
    setCurrentBuzz(freshBuzz);
  }, []);

  const showReveal = useCallback((details: ConnectedMatch): void => {
    isSheetOpen.current = true;
    setCurrentBuzz(null); // iOS shows one sheet at a time: the reveal replaces the buzz
    setNewConnection(details);
  }, []);

  const closeBuzz = (): void => { isSheetOpen.current = false; setCurrentBuzz(null); };
  const closeReveal = (): void => { isSheetOpen.current = false; setNewConnection(null); };
  return { currentBuzz, newConnection, offerBuzzes, showReveal, closeBuzz, closeReveal };
}
