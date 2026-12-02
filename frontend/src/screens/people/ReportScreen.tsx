// Report someone: pick a reason, add details if you like. They are blocked straight away and never told who reported them.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useEffect, useState } from "react"; // React tools
import { StyleSheet, View } from "react-native"; // building blocks

import { Banner } from "../../components/ui/Banner"; // errors
import { Button } from "../../components/ui/Button"; // submit
import { Chip } from "../../components/ui/Chip"; // reasons
import { TextField } from "../../components/ui/TextField"; // details
import { useAuth } from "../../context/AuthContext"; // token
import { useUpdates } from "../../context/UpdatesContext"; // refresh lists
import { MainStackParams } from "../../navigation/navigation_types"; // screen names
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { getSafetyOverview, reportConnection } from "../../server_calls/safety_calls"; // reasons and report
import { spacing } from "../../theme/theme"; // design system
import { AuthFormLayout } from "../onboarding/AuthFormLayout"; // form frame

export function ReportScreen({ route, navigation }: NativeStackScreenProps<MainStackParams, "Report">) {
  const { connectionId, firstName } = route.params;
  const { loginToken } = useAuth();
  const { checkNow } = useUpdates();
  const [reasons, setReasons] = useState<string[]>([]);
  const [reason, setReason] = useState<string | null>(null);
  const [details, setDetails] = useState<string>("");
  const [problem, setProblem] = useState<string | null>(null);
  const [isSending, setIsSending] = useState<boolean>(false);

  useEffect(() => { getSafetyOverview(loginToken).then((overview) => setReasons(overview.report_reasons)).catch(() => undefined); }, [loginToken]);

  async function send(): Promise<void> {
    setIsSending(true);
    try {
      await reportConnection(loginToken, connectionId, reason!, details.trim());
      checkNow();
      navigation.navigate("Tabs"); // the chat is gone now
    } catch (error) { setProblem(problemMessage(error)); setIsSending(false); }
  }

  return (
    <AuthFormLayout title={`Report ${firstName}`} subtitle={`The maintainers review every report. ${firstName} is blocked at once and is never told who reported them.`}
      onBack={() => navigation.goBack()} footerText="Only want distance?" footerAction="Go back and block instead" onFooterPress={() => navigation.goBack()}>
      <View style={styles.reasons}>
        {reasons.map((option) => <Chip key={option} tag={option} isChosen={reason === option} onPress={() => setReason(option)} />)}
      </View>
      <TextField label="What happened? (optional)" value={details} onChangeText={setDetails} multiline maxLength={500} />
      {problem && <Banner kind="error" message={problem} />}
      <Button title="Report and block" variant="danger" icon="flag-outline" onPress={send} loading={isSending} disabled={!reason} />
    </AuthFormLayout>
  );
}

const styles = StyleSheet.create({ reasons: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm, marginBottom: spacing.lg } });
