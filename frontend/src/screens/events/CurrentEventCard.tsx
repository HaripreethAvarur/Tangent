// The event I am in: name, big join code to share, how many joined, when it ends, and leaving.

import { Ionicons } from "@expo/vector-icons"; // icons
import { LinearGradient } from "expo-linear-gradient"; // ticket header
import { Alert, Share, StyleSheet, Text, View } from "react-native"; // building blocks

import { Button } from "../../components/ui/Button"; // share and leave
import { Card } from "../../components/ui/Card"; // the panel
import { TangentEvent } from "../../server_calls/event_calls"; // event shape
import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system

type Props = { event: TangentEvent; onLeave: () => void };

export function CurrentEventCard({ event, onLeave }: Props) {
  const endsAt = new Date(event.ends_at).toLocaleString([], { weekday: "short", hour: "numeric", minute: "2-digit" }); // "Fri 5:00 PM"
  function share(): void {
    Share.share({ message: `Join me at ${event.name} on Tangent. Open the app, go to Events and enter the code ${event.join_code}` });
  }
  function confirmLeave(): void {
    Alert.alert("Leave this event?", "You will go back to campus mode. You can rejoin with the code while it runs.",
      [{ text: "Stay", style: "cancel" }, { text: "Leave", style: "destructive", onPress: onLeave }]);
  }
  return (
    <Card style={styles.card}>
      <LinearGradient colors={gradients.buzz} style={styles.ticket}>
        <Ionicons name="ticket" size={26} color={colors.white} />
        <Text style={styles.name}>{event.name}</Text>
        <Text style={styles.meta}>{event.attendee_count} {event.attendee_count === 1 ? "person has" : "people have"} joined · ends {endsAt}</Text>
      </LinearGradient>
      <Text style={styles.label}>JOIN CODE</Text>
      <View style={styles.codeRow}>
        {[...event.join_code].map((character, position) => (
          <View key={position} style={styles.codeBox}><Text style={styles.codeCharacter}>{character}</Text></View>
        ))}
      </View>
      <Text style={styles.explain}>{event.is_online ? "This is an online event: you match with other attendees wherever they are, and nobody sees a distance."
        : "While you are here, you only match with other attendees, anywhere within about 500 m."}</Text>
      <Button title="Invite people" icon="share-outline" onPress={share} />
      <Button title="Leave event" variant="danger" icon="exit-outline" onPress={confirmLeave} />
    </Card>
  );
}

const styles = StyleSheet.create({
  card: { padding: 0, overflow: "hidden", gap: spacing.md, paddingBottom: spacing.lg },
  ticket: { padding: spacing.xl, gap: spacing.xs },
  name: { ...typography.title, color: colors.white },
  meta: { ...typography.small, color: colors.white, opacity: 0.9 },
  label: { ...typography.tiny, color: colors.textMuted, textAlign: "center" },
  codeRow: { flexDirection: "row", justifyContent: "center", gap: spacing.sm },
  codeBox: { width: 42, height: 52, borderRadius: radius.md, backgroundColor: colors.brandSoft, alignItems: "center", justifyContent: "center" },
  codeCharacter: { fontSize: 24, fontWeight: "800", color: colors.brandDeep },
  explain: { ...typography.small, color: colors.textMuted, textAlign: "center", paddingHorizontal: spacing.lg },
});
