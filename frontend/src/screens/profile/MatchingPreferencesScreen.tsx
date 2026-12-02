// My matching preferences: how far away people can be, and quiet hours with no buzzes.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useEffect, useState } from "react"; // React tools
import { StyleSheet, Text } from "react-native"; // building blocks

import { Banner } from "../../components/ui/Banner"; // errors
import { Button } from "../../components/ui/Button"; // save
import { SegmentedControl } from "../../components/ui/SegmentedControl"; // distance choice
import { ToggleRow } from "../../components/ui/ToggleRow"; // quiet hours on or off
import { useAuth } from "../../context/AuthContext"; // token
import { MainStackParams } from "../../navigation/navigation_types"; // screen names
import { getPreferences, MatchingPreferences, savePreferences } from "../../server_calls/preference_calls"; // GET and PUT
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { AuthFormLayout } from "../onboarding/AuthFormLayout"; // settings frame
import { HourStepper } from "./HourStepper"; // time pickers

const DISTANCES = [{ key: "200", label: "Campus · 200 m" }, { key: "1000", label: "Area · 1 km" }];

export function MatchingPreferencesScreen({ navigation }: NativeStackScreenProps<MainStackParams, "MatchingPreferences">) {
  const { loginToken } = useAuth();
  const [choices, setChoices] = useState<MatchingPreferences | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState<boolean>(false);
  useEffect(() => { getPreferences(loginToken).then(setChoices).catch((error) => setProblem(problemMessage(error))); }, [loginToken]);
  const change = (update: Partial<MatchingPreferences>) => setChoices({ ...choices!, ...update });

  async function save(): Promise<void> {
    setIsSaving(true);
    try {
      await savePreferences(loginToken, { ...choices!, utc_offset_minutes: -new Date().getTimezoneOffset() }); // the phone's time zone
      navigation.goBack();
    } catch (error) { setProblem(problemMessage(error)); setIsSaving(false); }
  }

  return (
    <AuthFormLayout title="Matching preferences" subtitle="Both people's choices must allow a match. Events always use the venue."
      onBack={() => navigation.goBack()} footerText="Want a break?" footerAction="Pause discovery on Discover" onFooterPress={() => navigation.goBack()}>
      {problem && <Banner kind="error" message={problem} />}
      {choices && (<>
        <Text style={styles.label}>How far away can people be?</Text>
        <SegmentedControl segments={DISTANCES} selectedKey={String(choices.radius_meters)} onSelect={(key) => change({ radius_meters: Number(key) })} />
        <ToggleRow icon="moon-outline" title="Quiet hours" description="No buzzes during these hours, in your time zone"
          value={choices.quiet_hours_enabled} onChange={(quiet_hours_enabled) => change({ quiet_hours_enabled })} />
        {choices.quiet_hours_enabled && (<>
          <HourStepper label="From" minute={choices.quiet_start_minute} onChange={(quiet_start_minute) => change({ quiet_start_minute })} />
          <HourStepper label="Until" minute={choices.quiet_end_minute} onChange={(quiet_end_minute) => change({ quiet_end_minute })} />
        </>)}
        <Button title="Save" onPress={save} loading={isSaving} style={styles.save} />
      </>)}
    </AuthFormLayout>
  );
}

const styles = StyleSheet.create({
  label: { ...typography.small, color: colors.textMuted, marginBottom: spacing.sm },
  save: { marginTop: spacing.xl },
});
