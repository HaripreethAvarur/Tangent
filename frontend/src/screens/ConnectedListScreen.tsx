// Everyone I connected with (both said yes): their first name and the interests we share. Tap a card to chat.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { Button, Pressable, ScrollView, StyleSheet, Text, View } from "react-native"; // screen building blocks

import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { ConnectedMatch, getConnectedMatches } from "../server_calls/match_calls"; // GET /matches/connected
import { screenStyles } from "./screen_styles"; // shared look

type Props = {
  loginToken: string;
  onOpenChat: (connection: ConnectedMatch) => void; // open the chat with this person
  onBack: () => void; // return to the Nearby screen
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
        // The whole card is one button. Screen readers announce it as "Chat with Sam, button".
        <Pressable key={connection.id} onPress={() => onOpenChat(connection)} accessibilityRole="button"
          accessibilityLabel={`Chat with ${connection.other_first_name}`} accessibilityHint="Opens your messages"
          style={({ pressed }) => [styles.card, pressed && styles.pressedCard]}>
          <Text style={styles.name}>{connection.other_first_name}</Text>
          <Text>You both like {connection.shared_tags.join(", ")}</Text>
          <Text style={styles.tapHint}>Tap to chat ›</Text>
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
  pressedCard: { backgroundColor: "#f0f0f0" }, // darker while a finger is on it, so the tap is felt
  name: { fontSize: 18, fontWeight: "bold", marginBottom: 4 },
  tapHint: { color: "#007aff", marginTop: 8 }, // shows the card can be tapped, now there is no Chat button
});
