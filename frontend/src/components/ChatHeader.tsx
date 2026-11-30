// The top of a chat: Back on its own line, then the other person's first name and what we both like, centred.

import { Button, StyleSheet, Text, View } from "react-native"; // building blocks

import { ConnectedMatch } from "../server_calls/match_calls"; // first name and shared tags

type Props = { connection: ConnectedMatch; onBack: () => void };

export function ChatHeader({ connection, onBack }: Props) {
  return (
    <View style={styles.header}>
      <View style={styles.backButton}><Button title="Back" onPress={onBack} /></View>
      <Text style={styles.name}>{connection.other_first_name}</Text>
      <Text style={styles.summary}>You both like {connection.shared_tags.join(", ")}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  header: { alignItems: "center", paddingBottom: 8, borderBottomWidth: 1, borderBottomColor: "#eee" }, // thin line under it
  backButton: { alignSelf: "flex-start" }, // top left, away from the name
  name: { fontSize: 22, fontWeight: "bold", marginTop: 4 },
  summary: { color: "#555", marginTop: 2, textAlign: "center" }, // "You both like music"
});
