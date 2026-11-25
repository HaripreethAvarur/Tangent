// The root of the phone app. For milestone 1 it checks the server and sends GPS every 15 seconds.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { StyleSheet, Text, View } from "react-native"; // basic building blocks of a screen

import { useSendLocationEvery15Seconds } from "./src/repeating_tasks/useSendLocationEvery15Seconds";
import { checkServerHealth } from "./src/server_calls/health_calls"; // GET /health
import { TEMPORARY_USER_ID } from "./src/settings/temporary_user_id"; // replaced by login in milestone 2

export default function App() {
  // The health message shown on screen; starts as a waiting message.
  const [serverStatusMessage, setServerStatusMessage] = useState<string>("Checking server...");
  const locationStatus = useSendLocationEvery15Seconds(TEMPORARY_USER_ID); // starts the 15 second loop

  useEffect(() => {
    checkServerHealth().then(setServerStatusMessage); // ask once when the app opens
  }, []); // the empty list means "run only on the first render"

  return (
    <View style={styles.screen}>
      <Text style={styles.title}>Tangent</Text>
      <Text>{serverStatusMessage}</Text>
      <Text style={styles.gap}>My user id: {TEMPORARY_USER_ID}</Text>
      <Text>Latitude: {locationStatus.latitude?.toFixed(5) ?? "waiting for GPS"}</Text>
      <Text>Longitude: {locationStatus.longitude?.toFixed(5) ?? "waiting for GPS"}</Text>
      <Text>Last sent: {locationStatus.lastSuccessfulSendTime ?? "not yet"}</Text>
      {locationStatus.problem && <Text style={styles.problem}>{locationStatus.problem}</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, alignItems: "center", justifyContent: "center", backgroundColor: "#fff" },
  title: { fontSize: 28, fontWeight: "bold", marginBottom: 12 }, // big app name at the top
  gap: { marginTop: 16 }, // space between the health line and the location lines
  problem: { color: "red", marginTop: 12, textAlign: "center" }, // errors stand out
});
