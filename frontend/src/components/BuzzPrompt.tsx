// The popup shown when the phone buzzes: "Someone within 50 m shares 1 of your interests. Want to say hi?"
// It never shows who the person is. That is only revealed after both say yes.

import { Button, Modal, StyleSheet, Text, View } from "react-native"; // popup and building blocks

import { PendingMatch } from "../server_calls/match_calls"; // what the server told us about the match

type Props = {
  match: PendingMatch | null; // null means no popup
  onYes: (match: PendingMatch) => void;
  onNo: (match: PendingMatch) => void;
};

export function BuzzPrompt({ match, onYes, onNo }: Props) {
  if (!match) return null; // nothing to show
  const interestWord = match.number_of_shared_tags === 1 ? "interest" : "interests"; // 1 interest, 2 interests
  return (
    <Modal transparent animationType="fade">
      <View style={styles.dimmedBackground}>
        <View style={styles.card}>
          <Text style={styles.message}>
            Someone {match.distance_bucket} shares {match.number_of_shared_tags} of your {interestWord}.
          </Text>
          <Text style={styles.question}>Want to say hi?</Text>
          <View style={styles.buttonRow}>
            <Button title="No" onPress={() => onNo(match)} />
            <Button title="Yes" onPress={() => onYes(match)} />
          </View>
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  dimmedBackground: { flex: 1, justifyContent: "center", padding: 24, backgroundColor: "rgba(0,0,0,0.5)" },
  card: { backgroundColor: "#fff", borderRadius: 16, padding: 24 }, // white box in the middle
  message: { fontSize: 18, textAlign: "center", marginBottom: 8 },
  question: { fontSize: 20, fontWeight: "bold", textAlign: "center", marginBottom: 16 },
  buttonRow: { flexDirection: "row", justifyContent: "space-around" }, // No on the left, Yes on the right
});
