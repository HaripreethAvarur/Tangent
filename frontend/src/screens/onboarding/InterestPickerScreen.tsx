// Pick interests from the fixed list. Used right after signup (onboarding) and later from Profile (edit).

import { useEffect, useState } from "react"; // React tools
import { ScrollView, StyleSheet, Text, View } from "react-native"; // building blocks
import { SafeAreaView } from "react-native-safe-area-context"; // clear of the notch and home bar

import { Banner } from "../../components/ui/Banner"; // errors
import { Button } from "../../components/ui/Button"; // save
import { Chip } from "../../components/ui/Chip"; // one tag
import { useAuth } from "../../context/AuthContext"; // profile and token
import { getInterestTags, updateProfile } from "../../server_calls/profile_calls"; // GET /interest-tags, PUT /profile
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { colors, spacing, typography } from "../../theme/theme"; // design system

type Props = { isOnboarding?: boolean; navigation?: { goBack: () => void } }; // navigation only when opened from Profile

export function InterestPickerScreen({ isOnboarding = false, navigation }: Props) {
  const { loginToken, profile, refreshProfile } = useAuth();
  const [allTags, setAllTags] = useState<string[]>([]);
  const [chosenTags, setChosenTags] = useState<string[]>(profile?.interest_tags ?? []);
  const [problem, setProblem] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState<boolean>(false);

  useEffect(() => { getInterestTags(loginToken).then(setAllTags).catch((error) => setProblem(problemMessage(error))); }, [loginToken]);

  function toggle(tag: string): void {
    setChosenTags(chosenTags.includes(tag) ? chosenTags.filter((chosen) => chosen !== tag) : [...chosenTags, tag]);
  }

  async function save(): Promise<void> {
    setIsSaving(true);
    try {
      await updateProfile(loginToken, profile!.first_name, chosenTags);
      await refreshProfile(); // onboarding: the app moves on to the main tabs by itself
      navigation?.goBack(); // editing: close the sheet
    } catch (error) { setProblem(problemMessage(error)); setIsSaving(false); }
  }

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.content}>
        <Text style={styles.step}>{isOnboarding ? "ONE LAST STEP" : "YOUR INTERESTS"}</Text>
        <Text style={styles.title}>What are you into?</Text>
        <Text style={styles.subtitle}>You only get buzzed for people who share at least one. Pick a few for better matches.</Text>
        <View style={styles.tags}>
          {allTags.map((tag) => <Chip key={tag} tag={tag} isChosen={chosenTags.includes(tag)} onPress={() => toggle(tag)} />)}
        </View>
        {problem && <Banner kind="error" message={problem} />}
      </ScrollView>
      <View style={styles.bottomBar}>
        <Button title={chosenTags.length ? `Save ${chosenTags.length} interest${chosenTags.length === 1 ? "" : "s"}` : "Pick at least one"}
          onPress={save} loading={isSaving} disabled={chosenTags.length === 0} />
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.xl, gap: spacing.sm },
  step: { ...typography.tiny, color: colors.brand },
  title: { ...typography.title, color: colors.text },
  subtitle: { ...typography.body, color: colors.textMuted },
  tags: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm, marginVertical: spacing.lg },
  bottomBar: { padding: spacing.lg, borderTopWidth: 1, borderTopColor: colors.border, backgroundColor: colors.surface },
});
