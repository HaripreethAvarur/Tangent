// The Events tab (conference mode): my current event, or join and create.

import { useFocusEffect } from "@react-navigation/native"; // reload whenever the tab is opened
import { useCallback, useState } from "react"; // React tools
import { ActivityIndicator } from "react-native"; // loading spinner

import { Screen } from "../../components/ui/Screen"; // frame
import { useAuth } from "../../context/AuthContext"; // token
import { useUpdates } from "../../context/UpdatesContext"; // refresh the mode everywhere after a change
import { createEvent, getCurrentEvent, joinEvent, leaveEvent, TangentEvent } from "../../server_calls/event_calls";
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { colors } from "../../theme/theme"; // design system
import { CurrentEventCard } from "./CurrentEventCard"; // in an event
import { JoinOrCreateEvent } from "./JoinOrCreateEvent"; // not in an event

export function EventsScreen() {
  const { loginToken } = useAuth();
  const { checkNow } = useUpdates();
  const [event, setEvent] = useState<TangentEvent | null | undefined>(undefined); // undefined while loading
  const [problem, setProblem] = useState<string | null>(null);

  const load = useCallback(() => { getCurrentEvent(loginToken).then(setEvent).catch((error) => setProblem(problemMessage(error))); }, [loginToken]);
  useFocusEffect(useCallback(() => { // fresh attendee count now, and every 30 seconds while the tab is open
    load();
    const timerId = setInterval(load, 30_000);
    return () => clearInterval(timerId);
  }, [load]));

  async function change(work: () => Promise<TangentEvent | null>): Promise<void> {
    try {
      setProblem(null);
      setEvent(await work());
      checkNow(); // Discover and the tab badge show the new mode at once
    } catch (error) { setProblem(problemMessage(error)); }
  }

  return (
    <Screen title="Events" subtitle={event ? "Conference mode is on" : "Meet people at the same conference"} onRefresh={load}>
      {event === undefined && !problem ? <ActivityIndicator color={colors.brand} /> : event ? (
        <CurrentEventCard event={event} onLeave={() => change(async () => { await leaveEvent(loginToken); return null; })} />
      ) : (
        <JoinOrCreateEvent problem={problem}
          onJoin={(code) => change(() => joinEvent(loginToken, code))}
          onCreate={(name, days, isOnline) => change(() => createEvent(loginToken, name, days, isOnline))} />
      )}
    </Screen>
  );
}
