// The buzz: "Someone within 50 m shares 2 of your interests. Want to say hi?" Never says who.

import { Ionicons } from "@expo/vector-icons"; // icon
import { LinearGradient } from "expo-linear-gradient"; // glowing icon
import { useEffect, useState } from "react"; // React tools
import { AccessibilityInfo, StyleSheet, Text } from "react-native"; // building blocks, screen reader

import { useAuth } from "../context/AuthContext"; // token
import { useUpdates } from "../context/UpdatesContext"; // the current buzz
import { t } from "../i18n/t"; // translations
import { answerMatch, ONLINE_EVENT_LABEL } from "../server_calls/match_calls"; // yes or no, and the online event label
import { problemMessage } from "../server_calls/problem_message"; // readable errors
import { colors, gradients, spacing, typography } from "../theme/theme"; // design system
import { BottomSheet } from "./BottomSheet"; // slide-up card
import { Button } from "./ui/Button"; // answers

export function BuzzSheet() {
  const { loginToken } = useAuth();
  const { currentBuzz, closeBuzz, checkNow } = useUpdates();
  const [noteFor, setNoteFor] = useState<{ buzzId: number; text: string } | null>(null); // after yes: waiting, or an error
  const [isSending, setIsSending] = useState<boolean>(false);
  const buzzId = currentBuzz?.id;
  useEffect(() => { if (buzzId) AccessibilityInfo.announceForAccessibility(t("buzz.announce")); }, [buzzId]); // screen readers hear it
  if (!currentBuzz) return null;
  const note = noteFor?.buzzId === currentBuzz.id ? noteFor.text : null; // a note from an earlier buzz is never shown
  const setNote = (text: string | null) => setNoteFor(text === null ? null : { buzzId: currentBuzz.id, text });
  const count = currentBuzz.number_of_shared_tags;

  async function answer(yesOrNo: "yes" | "no"): Promise<void> {
    setIsSending(true);
    try {
      const status = await answerMatch(loginToken, currentBuzz!.id, yesOrNo);
      if (status === "pending") setNote(t("buzz.waiting"));
      else close(); // declined, or connected: the reveal appears by itself
      checkNow();
    } catch (error) { setNote(problemMessage(error)); }
    setIsSending(false);
  }
  function close(): void { setNote(null); closeBuzz(); }

  return (
    <BottomSheet isVisible onDismiss={close}>
      <LinearGradient colors={gradients.buzz} style={styles.icon}><Ionicons name="sparkles" size={30} color={colors.white} /></LinearGradient>
      <Text style={styles.distance}>{t("buzz.someone", { distance: currentBuzz.distance_bucket === ONLINE_EVENT_LABEL ? t("buzz.atOnlineEvent") : currentBuzz.distance_bucket })}</Text>
      <Text style={styles.title}>{currentBuzz.matched_by === "answers" ? t("buzz.byAnswers") : count === 1 ? t("buzz.sharesOne") : t("buzz.sharesMany", { count })}</Text>
      <Text style={styles.body}>{note ?? t("buzz.question")}</Text>
      {note ? <Button title={t("buzz.gotIt")} variant="secondary" onPress={close} /> : (
        <>
          <Button title={t("buzz.yes")} icon="hand-left-outline" onPress={() => answer("yes")} loading={isSending} />
          <Button title={t("buzz.notNow")} variant="ghost" onPress={() => answer("no")} disabled={isSending} />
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
