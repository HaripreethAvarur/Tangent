// The reveal after a mutual yes: "You matched with Sam! You both like music." with a button straight to the chat.

import { StyleSheet, Text, View } from "react-native"; // building blocks

import { useUpdates } from "../context/UpdatesContext"; // the new connection
import { navigationRef } from "../navigation/navigation_ref"; // open the chat from above all screens
import { colors, spacing, typography } from "../theme/theme"; // design system
import { BottomSheet } from "./BottomSheet"; // slide-up card
import { Avatar } from "./ui/Avatar"; // their initial
import { Button } from "./ui/Button"; // actions
import { Chip } from "./ui/Chip"; // shared interests

export function RevealSheet() {
  const { newConnection, closeReveal } = useUpdates();
  if (!newConnection) return null;
  function openChat(): void {
    closeReveal();
    if (navigationRef.isReady()) navigationRef.navigate("Chat", { connectionId: newConnection!.id, firstName: newConnection!.other_first_name });
  }
  return (
    <BottomSheet isVisible onDismiss={closeReveal}>
      <View style={styles.avatarRing}><Avatar name={newConnection.other_first_name} size={80} /></View>
      <Text style={styles.kicker}>{"IT'S A MATCH"}</Text>
      <Text style={styles.title}>You matched with {newConnection.other_first_name}!</Text>
      <Text style={styles.body}>You both like</Text>
      <View style={styles.tags}>{newConnection.shared_tags.map((tag) => <Chip key={tag} tag={tag} small />)}</View>
      <Text style={styles.body}>They are close by. Say hi in the chat and find each other.</Text>
      <Button title="Say hi" icon="chatbubble-ellipses-outline" onPress={openChat} />
      <Button title="Later" variant="ghost" onPress={closeReveal} />
    </BottomSheet>
  );
}

const styles = StyleSheet.create({
  avatarRing: { alignSelf: "center", padding: 4, borderRadius: 48, borderWidth: 3, borderColor: colors.accent },
  kicker: { ...typography.tiny, color: colors.accent, textAlign: "center", letterSpacing: 2 },
  title: { ...typography.title, fontSize: 26, color: colors.text, textAlign: "center" },
  body: { ...typography.body, color: colors.textMuted, textAlign: "center" },
  tags: { flexDirection: "row", flexWrap: "wrap", justifyContent: "center", gap: spacing.sm },
});
