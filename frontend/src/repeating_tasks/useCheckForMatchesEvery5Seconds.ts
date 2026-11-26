// While the app is open, asks the server every 5 seconds for pending matches.
// When a match appears that this phone has not seen before, the phone vibrates and it becomes the current buzz.

import { useEffect, useRef, useState } from "react"; // React tools for running code and storing values
import { Vibration } from "react-native"; // the phone's vibration motor

import { getPendingMatches, PendingMatch } from "../server_calls/match_calls"; // GET /matches/pending

const CHECK_EVERY_MILLISECONDS = 5_000; // 5 seconds
const BUZZ_PATTERN_MILLISECONDS = [0, 400, 200, 400]; // wait 0, buzz, pause, buzz

// What the screen gets back: the match to show (or null) and a way to hide it.
type MatchCheckResult = { currentBuzz: PendingMatch | null; closeBuzz: () => void };

export function useCheckForMatchesEvery5Seconds(loginToken: string): MatchCheckResult {
  const [currentBuzz, setCurrentBuzz] = useState<PendingMatch | null>(null); // the match being shown, if any
  const alreadySeenMatchIds = useRef<Set<number>>(new Set()); // so each match buzzes only once

  useEffect(() => {
    async function checkForMatchesOnce(): Promise<void> {
      try {
        const pendingMatches = await getPendingMatches(loginToken);
        const newMatch = pendingMatches.find((match) => !alreadySeenMatchIds.current.has(match.id));
        if (newMatch) {
          alreadySeenMatchIds.current.add(newMatch.id); // never buzz for this one again
          Vibration.vibrate(BUZZ_PATTERN_MILLISECONDS); // the buzz
          setCurrentBuzz(newMatch); // shows the BuzzPrompt
        }
      } catch {
        // A missed check is fine: the next one comes in 5 seconds. Location errors are shown on screen already.
      }
    }
    checkForMatchesOnce(); // check right away
    const timerId = setInterval(checkForMatchesOnce, CHECK_EVERY_MILLISECONDS); // then keep checking
    return () => clearInterval(timerId); // stop when the screen goes away
  }, [loginToken]);

  const closeBuzz = () => setCurrentBuzz(null); // hides the prompt
  return { currentBuzz, closeBuzz };
}
