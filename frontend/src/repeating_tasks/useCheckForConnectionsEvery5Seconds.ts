// While the app is open, asks the server every 5 seconds for connected matches.
// A connection that appears while the app is open vibrates the phone and becomes the "new connection" to reveal.

import { useEffect, useRef, useState } from "react"; // React tools for running code and storing values
import { Vibration } from "react-native"; // the phone's vibration motor

import { ConnectedMatch, getConnectedMatches } from "../server_calls/match_calls"; // GET /matches/connected

const CHECK_EVERY_MILLISECONDS = 5_000; // 5 seconds

// What the screen gets back: the connection to reveal (or null) and a way to hide it.
type ConnectionCheckResult = { newConnection: ConnectedMatch | null; closeNewConnection: () => void };

export function useCheckForConnectionsEvery5Seconds(loginToken: string): ConnectionCheckResult {
  const [newConnection, setNewConnection] = useState<ConnectedMatch | null>(null); // shown in the RevealPrompt
  const alreadySeenMatchIds = useRef<Set<number> | null>(null); // null until the first check finishes

  useEffect(() => {
    async function checkForConnectionsOnce(): Promise<void> {
      try {
        const connectedMatches = await getConnectedMatches(loginToken);
        if (alreadySeenMatchIds.current === null) { // first check: older connections are not news
          alreadySeenMatchIds.current = new Set(connectedMatches.map((match) => match.id));
          return;
        }
        const brandNew = connectedMatches.find((match) => !alreadySeenMatchIds.current!.has(match.id));
        if (brandNew) {
          alreadySeenMatchIds.current.add(brandNew.id); // reveal each connection only once
          Vibration.vibrate([0, 400, 200, 400]); // buzz again: it is a match
          setNewConnection(brandNew);
        }
      } catch {
        // A missed check is fine: the next one comes in 5 seconds.
      }
    }
    checkForConnectionsOnce(); // check right away
    const timerId = setInterval(checkForConnectionsOnce, CHECK_EVERY_MILLISECONDS); // then keep checking
    return () => clearInterval(timerId); // stop when the screen goes away
  }, [loginToken]);

  return { newConnection, closeNewConnection: () => setNewConnection(null) };
}
