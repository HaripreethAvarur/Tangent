// The Discover tab: the radar, which mode I am in (campus or an event), my interests, and how privacy works.

import { Ionicons } from "@expo/vector-icons"; // icons
import { NavigationProp, ParamListBase, useNavigation } from "@react-navigation/native"; // move between tabs
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { Card } from "../../components/ui/Card"; // panels
import { Chip } from "../../components/ui/Chip"; // interest tags
import { PromiseCard } from "../../components/ui/PromiseCard"; // privacy explanation
import { Screen } from "../../components/ui/Screen"; // frame
import { useAuth } from "../../context/AuthContext"; // my name and interests
import { useUpdates } from "../../context/UpdatesContext"; // event name
import { colors, radius, spacing, typography } from "../../theme/theme"; // design system
import { AboutYouPrompt } from "./AboutYouPrompt"; // invite to write, until they do
import { DiscoveryCard } from "./DiscoveryCard"; // the radar card

const PRIVACY_POINTS = [ // what is and is not shared, in plain words
  { icon: "eye-off-outline" as const, text: "Others only ever see a rough distance, never where you are." },
  { icon: "time-outline" as const, text: "Your position stops being used for matching after 2 minutes." },
  { icon: "lock-closed-outline" as const, text: "Your name is revealed only if you both say yes." },
];

export function DiscoverScreen() {
  const { profile } = useAuth();
  const { updates } = useUpdates();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const eventName = updates?.event_name; // null means campus mode
  return (
    <Screen title={`Hi ${profile?.first_name ?? "there"}`} subtitle={eventName ? `At ${eventName}` : "Campus mode"}>
      <DiscoveryCard />
      <AboutYouPrompt />
      <Pressable accessibilityRole="button" onPress={() => navigation.navigate("Events")} style={({ pressed }) => pressed && styles.pressed}>
        <Card style={styles.modeCard}>
          <View style={styles.modeIcon}><Ionicons name={eventName ? "ticket" : "school-outline"} size={22} color={colors.brand} /></View>
          <View style={styles.flex}>
            <Text style={styles.cardTitle}>{eventName ? `You're at ${eventName}` : "At a conference or event?"}</Text>
            <Text style={styles.muted}>{eventName ? "Only fellow attendees can match with you." : "Join its event to meet only the people there."}</Text>
          </View>
          <Ionicons name="chevron-forward" size={20} color={colors.textFaint} />
        </Card>
      </Pressable>
      <Card style={styles.gap}>
        <View style={styles.row}>
          <Text style={[styles.cardTitle, styles.flex]}>Your interests</Text>
          <Pressable accessibilityRole="button" accessibilityLabel="Edit interests" onPress={() => navigation.navigate("EditInterests")} hitSlop={8}><Text style={styles.link}>Edit</Text></Pressable>
        </View>
        <View style={styles.tags}>{profile?.interest_tags.map((tag) => <Chip key={tag} tag={tag} small />)}</View>
      </Card>
      <PromiseCard promises={PRIVACY_POINTS} />
    </Screen>
  );
}

const styles = StyleSheet.create({
  pressed: { opacity: 0.78 }, // feedback while the event card is held
  modeCard: { flexDirection: "row", alignItems: "center", gap: spacing.md },
  modeIcon: { width: 44, height: 44, borderRadius: radius.md, backgroundColor: colors.brandSoft, alignItems: "center", justifyContent: "center" },
  flex: { flex: 1 },
  gap: { gap: spacing.md },
  row: { flexDirection: "row", alignItems: "center", gap: spacing.sm },
  tags: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  cardTitle: { ...typography.bodyStrong, color: colors.text },
  muted: { ...typography.small, color: colors.textMuted },
  link: { ...typography.bodyStrong, color: colors.brand },
});
