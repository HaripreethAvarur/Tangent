// Everyone I connected with (both said yes): their first name and the interests we share.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { Button, Pressable, ScrollView, StyleSheet, Text, View } from "react-native"; // screen building blocks

import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { ConnectedMatch, getConnectedMatches } from "../server_calls/match_calls"; // GET /matches/connected
import { screenStyles } from "./screen_styles"; // shared look

type Props = {
  loginToken: string;
  onOpenChat: (connection: ConnectedMatch) => void; // tapping a person opens the chat with them
  onBack: () => void; // returns to the Nearby screen
};

export function ConnectedListScreen({ loginToken, onOpenChat, onBack }: Props) {
  const [connections, setConnections] = useState<ConnectedMatch[] | null>(null); // null while loading
  const [problem, setProblem] = useState<string | null>(null); // error from the server, if any

  useEffect(() => {
    getConnectedMatches(loginToken).then(setConnections).catch((error) => setProblem((error as ServerProblem).message));
  }, [loginToken]);

  return (
    <ScrollView contentContainerStyle={screenStyles.screen}>
      <Text style={screenStyles.title}>My connections</Text>
      {connections === null && !problem && <Text style={screenStyles.centeredText}>Loading...</Text>}
      {connections?.length === 0 && <Text style={screenStyles.centeredText}>No connections yet. Keep the app open on campus!</Text>}
      {connections?.map((connection) => (
        <Pressable key={connection.id} style={styles.card} onPress={() => onOpenChat(connection)}>
          <Text style={styles.name}>{connection.other_first_name}</Text>
          <Text>You both like {connection.shared_tags.join(", ")}</Text>
          <Text style={styles.chatHint}>Tap to chat</Text>
        </Pressable>
      ))}
      {problem && <Text style={screenStyles.problem}>{problem}</Text>}
      <View style={screenStyles.gap} />
      <Button title="Back" onPress={onBack} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  card: { borderWidth: 1, borderColor: "#ddd", borderRadius: 12, padding: 16, marginBottom: 12 }, // one person
  name: { fontSize: 18, fontWeight: "bold", marginBottom: 4 },
  chatHint: { color: "#2563eb", marginTop: 6 }, // tells people the card is tappable
});
