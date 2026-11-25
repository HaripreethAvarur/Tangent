// The root of the phone app. For milestone 0 it only checks that the server is reachable.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { StyleSheet, Text, View } from "react-native"; // basic building blocks of a screen

import { checkServerHealth } from "./src/server_calls/health_calls"; // GET /health

export default function App() {
  // The message shown on screen; starts as a waiting message.
  const [serverStatusMessage, setServerStatusMessage] = useState<string>("Checking server...");

  useEffect(() => {
    checkServerHealth().then(setServerStatusMessage); // ask once when the app opens
  }, []); // the empty list means "run only on the first render"

  return (
    <View style={styles.screen}>
      <Text style={styles.title}>Tangent</Text>
      <Text>{serverStatusMessage}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, alignItems: "center", justifyContent: "center", backgroundColor: "#fff" },
  title: { fontSize: 28, fontWeight: "bold", marginBottom: 12 }, // big app name at the top
});
