// The reveal after a mutual yes: "You matched with Sam! You both like music." with a button straight to the chat.

import { useEffect } from "react"; // React tool
import { AccessibilityInfo, StyleSheet, Text, View } from "react-native"; // building blocks, screen reader

import { useUpdates } from "../context/UpdatesContext"; // the new connection
import { t } from "../i18n/t"; // translations
import { navigationRef } from "../navigation/navigation_ref"; // open the chat from above all screens
import { colors, spacing, typography } from "../theme/theme"; // design system
import { BottomSheet } from "./BottomSheet"; // slide-up card
import { Avatar } from "./ui/Avatar"; // their initial
import { Button } from "./ui/Button"; // actions
import { Chip } from "./ui/Chip"; // shared interests

export function RevealSheet() {
  const { newConnection, closeReveal } = useUpdates();
  const matchedName = newConnection?.other_first_name;
  useEffect(() => { if (matchedName) AccessibilityInfo.announceForAccessibility(t("reveal.title", { name: matchedName })); }, [matchedName]);
  if (!newConnection) return null;
  function openChat(): void {
    closeReveal();
    if (navigationRef.isReady()) navigationRef.navigate("Chat", { connectionId: newConnection!.id, firstName: newConnection!.other_first_name });
  }
  return (
    <BottomSheet isVisible onDismiss={closeReveal}>
      <View style={styles.avatarRing}><Avatar name={newConnection.other_first_name} size={80} /></View>
      <Text style={styles.kicker}>{t("reveal.kicker")}</Text>
      <Text style={styles.title}>{t("reveal.title", { name: newConnection.other_first_name })}</Text>
      {newConnection.shared_tags.length > 0 && <Text style={styles.body}>{t("reveal.bothLike")}</Text>}
      <View style={styles.tags}>{newConnection.shared_tags.map((tag) => <Chip key={tag} tag={tag} small />)}</View>
      {newConnection.why_you_might_click && <Text style={styles.why}>{t("reveal.why")}: {newConnection.why_you_might_click}</Text>}
      <Text style={styles.body}>{t("reveal.closeBy")}</Text>
      <Button title={t("reveal.sayHi")} icon="chatbubble-ellipses-outline" onPress={openChat} />
      <Button title={t("reveal.later")} variant="ghost" onPress={closeReveal} />
    </BottomSheet>
  );
}

const styles = StyleSheet.create({
  avatarRing: { alignSelf: "center", padding: 4, borderRadius: 48, borderWidth: 3, borderColor: colors.accent },
  kicker: { ...typography.tiny, color: colors.accent, textAlign: "center", letterSpacing: 2 },
  title: { ...typography.title, fontSize: 26, color: colors.text, textAlign: "center" },
  body: { ...typography.body, color: colors.textMuted, textAlign: "center" },
  why: { ...typography.bodyStrong, color: colors.brandDeep, textAlign: "center" }, // the AI judge's line
  tags: { flexDirection: "row", flexWrap: "wrap", justifyContent: "center", gap: spacing.sm },
});
