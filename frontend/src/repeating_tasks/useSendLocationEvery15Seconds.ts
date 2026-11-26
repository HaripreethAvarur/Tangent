// While the app is open, reads the GPS position every 15 seconds and sends it to the backend.

import * as Location from "expo-location"; // GPS access on the phone
import { useEffect, useState } from "react"; // React tools for running code and storing values

import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { sendLocationToServer } from "../server_calls/location_calls"; // POST /location

const SEND_EVERY_MILLISECONDS = 15_000; // 15 seconds

// Everything the screen needs to show about the last send.
export type LocationSendStatus = {
  latitude: number | null; // null until the first GPS reading
  longitude: number | null;
  lastSuccessfulSendTime: string | null; // clock time of the last send the server confirmed
  problem: string | null; // a readable error, or null when everything works
};

export function useSendLocationEvery15Seconds(loginToken: string): LocationSendStatus {
  const [status, setStatus] = useState<LocationSendStatus>({
    latitude: null, longitude: null, lastSuccessfulSendTime: null, problem: null,
  });

  useEffect(() => {
    async function readAndSendLocationOnce(): Promise<void> {
      try {
        const permission = await Location.requestForegroundPermissionsAsync(); // asks only the first time
        if (permission.status !== "granted") {
          setStatus((previous) => ({ ...previous, problem: "Location permission was not given" }));
          return; // nothing to send without permission
        }
        const position = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High });
        const { latitude, longitude } = position.coords; // degrees, as numbers
        setStatus((previous) => ({ ...previous, latitude, longitude })); // show it even if the send fails
        await sendLocationToServer(loginToken, latitude, longitude); // throws if the server refused
        const sendTime = new Date().toLocaleTimeString(); // for example "3:42:10 PM"
        setStatus((previous) => ({ ...previous, lastSuccessfulSendTime: sendTime, problem: null }));
      } catch (error) {
        const message = (error as ServerProblem).message ?? String(error); // server problem or GPS error
        setStatus((previous) => ({ ...previous, problem: message }));
      }
    }
    readAndSendLocationOnce(); // send right away instead of waiting 15 seconds
    const timerId = setInterval(readAndSendLocationOnce, SEND_EVERY_MILLISECONDS); // then keep repeating
    return () => clearInterval(timerId); // stop the timer when the screen goes away
  }, [loginToken]);

  return status;
}
