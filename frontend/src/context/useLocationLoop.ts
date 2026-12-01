// The 15 second loop behind discovery: read GPS, and send it unless discovery is paused.

import * as Location from "expo-location"; // GPS access on the phone
import { useEffect, useState } from "react"; // React tools

import { sendLocationToServer } from "../server_calls/location_calls"; // POST /location
import { problemMessage } from "../server_calls/problem_message"; // readable errors

const SEND_EVERY_MILLISECONDS = 15_000; // 15 seconds

export type Coordinates = { latitude: number; longitude: number };

// Runs only while logged in, on screen, and allowed to use location.
type LoopState = { coordinates: Coordinates | null; lastSentAt: Date | null; problem: string | null };

export function useLocationLoop(loginToken: string, shouldRun: boolean, isDiscoverable: boolean): LoopState {
  const [coordinates, setCoordinates] = useState<Coordinates | null>(null); // also used for the travel city
  const [lastSentAt, setLastSentAt] = useState<Date | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  useEffect(() => {
    if (!loginToken || !shouldRun) return;
    async function readAndSendOnce(): Promise<void> {
      try {
        const position = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High });
        setCoordinates({ latitude: position.coords.latitude, longitude: position.coords.longitude });
        if (!isDiscoverable) return; // paused: keep the reading for travel mode, but send nothing
        await sendLocationToServer(loginToken, position.coords.latitude, position.coords.longitude);
        setLastSentAt(new Date());
        setProblem(null);
      } catch (error) { setProblem(problemMessage(error)); }
    }
    readAndSendOnce();
    const timerId = setInterval(readAndSendOnce, SEND_EVERY_MILLISECONDS);
    return () => clearInterval(timerId); // stop in the background or when paused settings change
  }, [loginToken, shouldRun, isDiscoverable]);
  return { coordinates, lastSentAt, problem };
}
