// The 15 second loop behind discovery: read GPS, and send it only while sharing is on. The next round waits for this one.

import * as Location from "expo-location"; // GPS access on the phone
import { useEffect, useState } from "react"; // React tools

import { sendLocationToServer } from "../server_calls/location_calls"; // POST /location
import { problemMessage } from "../server_calls/problem_message"; // readable errors

const SEND_EVERY_MILLISECONDS = 15_000; // 15 seconds

export type Coordinates = { latitude: number; longitude: number };

export function useLocationLoop(
  loginToken: string,
  shouldRun: boolean, // logged in, app in front, permission granted
  isDiscoverable: boolean,
  upload: React.RefObject<Promise<void> | null>, // the send in flight, shared with the pause
  sharingEnabled: React.RefObject<boolean>, // switched off at the moment of pausing
) {
  const [coordinates, setCoordinates] = useState<Coordinates | null>(null); // also used for the travel city
  const [lastSentAt, setLastSentAt] = useState<Date | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  useEffect(() => {
    if (!loginToken || !shouldRun) return;
    let cancelled = false; // set when the app goes to the background or settings change
    let timer: ReturnType<typeof setTimeout> | undefined;

    async function readAndSend(): Promise<void> {
      try {
        const { coords: { latitude, longitude } } = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High });
        if (cancelled) return;
        setCoordinates({ latitude, longitude });
        if (!isDiscoverable || !sharingEnabled.current) return; // paused: keep the reading for travel mode, send nothing
        await upload.current; // never two sends at once
        if (cancelled || !sharingEnabled.current) return; // paused while waiting: GPS that arrives late is never sent
        const request = sendLocationToServer(loginToken, latitude, longitude);
        upload.current = request; // a pause waits for this before deleting
        try {
          await request;
          if (!cancelled && sharingEnabled.current) { setLastSentAt(new Date()); setProblem(null); }
        } finally {
          if (upload.current === request) upload.current = null;
        }
      } catch (error) {
        if (!cancelled && sharingEnabled.current) setProblem(problemMessage(error));
      } finally {
        if (!cancelled) timer = setTimeout(readAndSend, SEND_EVERY_MILLISECONDS); // next round only after this one ends
      }
    }

    void readAndSend(); // once straight away
    return () => { cancelled = true; clearTimeout(timer); };
  }, [loginToken, shouldRun, isDiscoverable, upload, sharingEnabled]);

  const resetStatus = () => { setLastSentAt(null); setProblem(null); }; // used when the switch changes
  return { coordinates, lastSentAt, problem, resetStatus };
}
