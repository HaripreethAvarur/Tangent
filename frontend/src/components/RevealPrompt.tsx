// The popup shown after both people said yes: "You matched with Sam! You both like music."

import { Button, Modal, StyleSheet, Text, View } from "react-native"; // popup and building blocks

import { ConnectedMatch } from "../server_calls/match_calls"; // first name and shared tags

type Props = {
  connection: ConnectedMatch | null; // null means no popup
  onSayHi: () => void; // open the chat with this person
  onSeeConnections: () => void; // open the list of everyone I connected with
  onClose: () => void;
};

export function RevealPrompt({ connection, onSayHi, onSeeConnections, onClose }: Props) {
  if (!connection) return null; // nothing to show
  return (
    <Modal transparent animationType="fade">
      <View style={styles.dimmedBackground}>
        <View style={styles.card}>
          <Text style={styles.title}>You matched with {connection.other_first_name}!</Text>
          <Text style={styles.message}>You both like {connection.shared_tags.join(", ")}.</Text>
          <Text style={styles.message}>They are close by. Go say hi!</Text>
          <Button title="Say hi" onPress={onSayHi} />
          <Button title="See my connections" onPress={onSeeConnections} />
          <Button title="Close" onPress={onClose} />
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  dimmedBackground: { flex: 1, justifyContent: "center", padding: 24, backgroundColor: "rgba(0,0,0,0.5)" },
  card: { backgroundColor: "#fff", borderRadius: 16, padding: 24 }, // white box in the middle
  title: { fontSize: 22, fontWeight: "bold", textAlign: "center", marginBottom: 12 },
  message: { fontSize: 18, textAlign: "center", marginBottom: 12 },
});
