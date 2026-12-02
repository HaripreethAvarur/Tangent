// The buzz: "Someone within 50 m shares 2 of your interests. Want to say hi?" Never says who.

import { Ionicons } from "@expo/vector-icons"; // icon
import { LinearGradient } from "expo-linear-gradient"; // glowing icon
import { useState } from "react"; // React tool for storing values
import { StyleSheet, Text } from "react-native"; // building blocks

import { useAuth } from "../context/AuthContext"; // token
import { useUpdates } from "../context/UpdatesContext"; // the current buzz
import { answerMatch } from "../server_calls/match_calls"; // yes or no
import { problemMessage } from "../server_calls/problem_message"; // readable errors
import { colors, gradients, spacing, typography } from "../theme/theme"; // design system
import { BottomSheet } from "./BottomSheet"; // slide-up card
import { Button } from "./ui/Button"; // answers

export function BuzzSheet() {
  const { loginToken } = useAuth();
  const { currentBuzz, closeBuzz, checkNow } = useUpdates();
  const [noteFor, setNoteFor] = useState<{ buzzId: number; text: string } | null>(null); // after yes: waiting, or an error
  const [isSending, setIsSending] = useState<boolean>(false);
  if (!currentBuzz) return null;
  const note = noteFor?.buzzId === currentBuzz.id ? noteFor.text : null; // a note from an earlier buzz is never shown
  const setNote = (text: string | null) => setNoteFor(text === null ? null : { buzzId: currentBuzz.id, text });
  const count = currentBuzz.number_of_shared_tags;

  async function answer(yesOrNo: "yes" | "no"): Promise<void> {
    setIsSending(true);
    try {
      const status = await answerMatch(loginToken, currentBuzz!.id, yesOrNo);
      if (status === "pending") setNote("You said yes! Waiting for them (up to 2 minutes). We will let you know.");
      else close(); // declined, or connected: the reveal appears by itself
      checkNow();
    } catch (error) { setNote(problemMessage(error)); }
    setIsSending(false);
  }
  function close(): void { setNote(null); closeBuzz(); }

  return (
    <BottomSheet isVisible onDismiss={close}>
      <LinearGradient colors={gradients.buzz} style={styles.icon}><Ionicons name="sparkles" size={30} color={colors.white} /></LinearGradient>
      <Text style={styles.distance}>Someone {currentBuzz.distance_bucket}</Text>
      <Text style={styles.title}>shares {count} of your interest{count === 1 ? "" : "s"}</Text>
      <Text style={styles.body}>{note ?? "Want to say hi? Your name is shared only if you both tap yes."}</Text>
      {note ? <Button title="Got it" variant="secondary" onPress={close} /> : (
        <>
          <Button title="Yes, say hi" icon="hand-left-outline" onPress={() => answer("yes")} loading={isSending} />
          <Button title="Not now" variant="ghost" onPress={() => answer("no")} disabled={isSending} />
        </>
      )}
    </BottomSheet>
  );
}

const styles = StyleSheet.create({
  icon: { width: 64, height: 64, borderRadius: 32, alignSelf: "center", alignItems: "center", justifyContent: "center" },
  distance: { ...typography.small, color: colors.accent, textAlign: "center", textTransform: "uppercase", letterSpacing: 1 },
  title: { ...typography.title, fontSize: 24, color: colors.text, textAlign: "center" },
  body: { ...typography.body, color: colors.textMuted, textAlign: "center", marginBottom: spacing.sm },
});
