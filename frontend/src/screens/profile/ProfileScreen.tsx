// The Profile tab: who I am, my interests, how my data is handled, and logging out.

import { NavigationProp, ParamListBase, useNavigation } from "@react-navigation/native"; // open the interest editor
import { Alert, StyleSheet, Text, View } from "react-native"; // building blocks

import { Button } from "../../components/ui/Button"; // actions
import { Card } from "../../components/ui/Card"; // panels
import { Chip } from "../../components/ui/Chip"; // interests
import { Screen } from "../../components/ui/Screen"; // frame
import { useAuth } from "../../context/AuthContext"; // profile and sign out
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { ProfileActionsCard } from "./ProfileActionsCard"; // download data, source code, delete account
import { ProfileHeader } from "./ProfileHeader"; // avatar, name, email

const DATA_FACTS = [ // short, honest facts about what the server keeps
  ["Location", "Kept for 2 minutes while discovery is on, never shown to anyone"],
  ["Name", "Only your first name, only after you both say yes"],
  ["Travel city", "Only with a travel switch on, only for friends, gone after 12 hours"],
  ["Password", "Stored as a salted hash, never readable"],
  ["Your control", "Download everything or delete your account below, any time"],
];

export function ProfileScreen() {
  const { profile, signOut } = useAuth();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  function confirmLogOut(): void {
    Alert.alert("Log out?", "You will stop being discoverable on this phone.", [
      { text: "Cancel", style: "cancel" }, { text: "Log out", style: "destructive", onPress: signOut }]);
  }
  return (
    <Screen>
      <ProfileHeader firstName={profile?.first_name ?? "?"} email={profile?.email ?? ""} />
      <Card style={styles.gap}>
        <Text style={styles.title}>Interests</Text>
        <View style={styles.tags}>{profile?.interest_tags.map((tag) => <Chip key={tag} tag={tag} small />)}</View>
        <Button title="Edit interests" icon="create-outline" variant="secondary" onPress={() => navigation.navigate("EditInterests")} />
      </Card>
      <Card style={styles.gap}>
        <Text style={styles.title}>Your data</Text>
        {DATA_FACTS.map(([label, fact]) => (
          <View key={label} style={styles.fact}>
            <Text style={styles.factLabel}>{label}</Text>
            <Text style={styles.factText}>{fact}</Text>
          </View>
        ))}
      </Card>
      <ProfileActionsCard />
      <Button title="Log out" icon="log-out-outline" variant="danger" onPress={confirmLogOut} />
      <Text style={styles.version}>Tangent · free and open source (AGPL-3.0) · made at the University of Michigan</Text>
    </Screen>
  );
}

const styles = StyleSheet.create({
  gap: { gap: spacing.md },
  title: { ...typography.heading, color: colors.text },
  tags: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  fact: { gap: 2 },
  factLabel: { ...typography.bodyStrong, color: colors.text },
  factText: { ...typography.small, color: colors.textMuted },
  version: { ...typography.small, color: colors.textFaint, textAlign: "center" },
});
