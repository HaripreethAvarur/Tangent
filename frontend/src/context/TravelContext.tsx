// Travel mode: the two switches, the city worked out ON THE PHONE (only its name is sent), and friends here.

import * as Location from "expo-location"; // turns GPS into a city name on the device itself
import { createContext, useContext, useEffect, useRef, useState } from "react"; // React tools

import { problemMessage } from "../server_calls/problem_message"; // readable errors
import { FriendsHere, getTravelSettings, reportCity, saveTravelSettings, TravelSettings } from "../server_calls/travel_calls";
import { useAuth } from "./AuthContext"; // the login token
import { useLocationSharing } from "./LocationContext"; // the latest GPS reading
import { useAppIsActive } from "./useAppIsActive"; // stop in the background

const REPORT_EVERY_MILLISECONDS = 10 * 60_000; // a city does not change often: every 10 minutes is plenty

type TravelValue = {
  settings: TravelSettings;
  friendsHere: FriendsHere | null;
  problem: string | null;
  notice: string | null; // "Sam is in Chicago too!" shown as a toast
  changeSettings: (newSettings: TravelSettings) => Promise<void>;
  clearNotice: () => void;
};

const TravelContext = createContext<TravelValue | null>(null);

export function TravelProvider({ children }: { children: React.ReactNode }) {
  const { loginToken } = useAuth();
  const { coordinates } = useLocationSharing();
  const isActive = useAppIsActive();
  const [settings, setSettings] = useState<TravelSettings>({ travelling: false, visible_to_visiting_friends: false });
  const [friendsHere, setFriendsHere] = useState<FriendsHere | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const announcedFriendIds = useRef<Set<number>>(new Set()); // each friend is announced once per city
  const latestCoordinates = useRef(coordinates); // always the newest GPS reading, even inside the timer
  useEffect(() => { latestCoordinates.current = coordinates; }, [coordinates]);
  const hasCoordinates = coordinates !== null; // reporting starts once there is a first GPS reading
  const anySwitchOn = settings.travelling || settings.visible_to_visiting_friends;

  useEffect(() => { if (loginToken) getTravelSettings(loginToken).then(setSettings).catch(() => undefined); }, [loginToken]);

  useEffect(() => {
    if (!loginToken || !isActive || !anySwitchOn || !hasCoordinates) return; // nothing to report
    async function reportOnce(): Promise<void> {
      try {
        const [address] = await Location.reverseGeocodeAsync(latestCoordinates.current!); // on the phone: GPS never leaves it here
        if (!address) return;
        const found = await reportCity(loginToken, {
          city: address.city ?? address.subregion ?? address.district ?? "Unknown", region: address.region ?? "", country: address.country ?? "" });
        setFriendsHere(found);
        setProblem(null);
        const newcomers = found.friends.filter((friend) => !announcedFriendIds.current.has(friend.friendship_id));
        newcomers.forEach((friend) => announcedFriendIds.current.add(friend.friendship_id));
        if (newcomers.length > 0) setNotice(`${newcomers.map((friend) => friend.first_name).join(", ")} ${newcomers.length === 1 ? "is" : "are"} in ${found.city_label} too!`);
      } catch (error) { setProblem(problemMessage(error)); }
    }
    reportOnce();
    const timerId = setInterval(reportOnce, REPORT_EVERY_MILLISECONDS);
    return () => clearInterval(timerId);
  }, [loginToken, isActive, anySwitchOn, hasCoordinates, settings.travelling]);

  const changeSettings = async (newSettings: TravelSettings): Promise<void> => {
    setSettings(await saveTravelSettings(loginToken, newSettings)); // turning both off deletes my city on the server
    if (!newSettings.travelling && !newSettings.visible_to_visiting_friends) setFriendsHere(null);
  };
  const value = { settings, friendsHere, problem, notice, changeSettings, clearNotice: () => setNotice(null) };
  return <TravelContext.Provider value={value}>{children}</TravelContext.Provider>;
}

export function useTravel(): TravelValue {
  return useContext(TravelContext)!; // always inside TravelProvider (see App.tsx)
}
