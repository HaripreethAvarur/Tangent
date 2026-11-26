// The popup shown when the phone buzzes: "Someone within 50 m shares 1 of your interests. Want to say hi?"
// It never shows who the person is. Yes and No are sent to the server.

import { useState } from "react"; // React tool for storing values
import { Button, Modal, StyleSheet, Text, View } from "react-native"; // popup and building blocks

import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { answerMatch, PendingMatch } from "../server_calls/match_calls"; // POST /matches/{id}/answer

type Props = { match: PendingMatch | null; loginToken: string; onClose: () => void }; // null match means no popup

export function BuzzPrompt({ match, loginToken, onClose }: Props) {
  const [note, setNote] = useState<string | null>(null); // replaces the question after answering yes, or an error

  if (!match) return null; // nothing to show
  const interestWord = match.number_of_shared_tags === 1 ? "interest" : "interests"; // 1 interest, 2 interests

  async function sendAnswer(yesOrNo: "yes" | "no"): Promise<void> {
    try {
      const newStatus = await answerMatch(loginToken, match!.id, yesOrNo);
      if (newStatus === "pending") return setNote("Waiting for them to say yes (up to 2 minutes)..."); // only I said yes
      closePopup(); // declined, or connected (the reveal popup follows within 5 seconds)
    } catch (error) {
      setNote((error as ServerProblem).message); // for example "This match is already expired"
    }
  }

  function closePopup(): void {
    setNote(null); // reset for the next buzz
    onClose();
  }

  return (
    <Modal transparent animationType="fade">
      <View style={styles.dimmedBackground}>
        <View style={styles.card}>
          <Text style={styles.message}>Someone {match.distance_bucket} shares {match.number_of_shared_tags} of your {interestWord}.</Text>
          {note ? <Text style={styles.message}>{note}</Text> : <Text style={styles.question}>Want to say hi?</Text>}
          <View style={styles.buttonRow}>
            {note ? <Button title="Close" onPress={closePopup} /> : <>
              <Button title="No" onPress={() => sendAnswer("no")} />
              <Button title="Yes" onPress={() => sendAnswer("yes")} />
            </>}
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
