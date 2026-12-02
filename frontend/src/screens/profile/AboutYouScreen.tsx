// "About you": answer a few questions in your own words. People are matched by what they mean, not by keywords.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useEffect, useState } from "react"; // React tools
import { StyleSheet, Text } from "react-native"; // building blocks

import { Banner } from "../../components/ui/Banner"; // privacy note and errors
import { Button } from "../../components/ui/Button"; // save
import { TextField } from "../../components/ui/TextField"; // the answers
import { useAuth } from "../../context/AuthContext"; // token
import { MainStackParams } from "../../navigation/navigation_types"; // screen names
import { About, getAbout, saveAbout } from "../../server_calls/about_calls"; // GET and PUT /about
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { AuthFormLayout } from "../onboarding/AuthFormLayout"; // form frame

export function AboutYouScreen({ navigation }: NativeStackScreenProps<MainStackParams, "AboutYou">) {
  const { loginToken } = useAuth();
  const [about, setAbout] = useState<About | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [problem, setProblem] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState<boolean>(false);
  useEffect(() => {
    getAbout(loginToken).then((loaded) => { setAbout(loaded); setAnswers(loaded.answers); }).catch((error) => setProblem(problemMessage(error)));
  }, [loginToken]);

  async function save(): Promise<void> {
    setIsSaving(true);
    try { await saveAbout(loginToken, answers); navigation.goBack(); } catch (error) { setProblem(problemMessage(error)); setIsSaving(false); }
  }

  const whoReads = about?.ai_service ? `a language model on the Tangent server and ${about.ai_service} (never with your name or contact details)` : "a language model on the Tangent server";
  return (
    <AuthFormLayout title="About you" subtitle="Write as much as you like. We match people by what they mean, not by keywords. Every question is optional."
      onBack={() => navigation.goBack()} footerText="Prefer tags only?" footerAction="Leave these empty" onFooterPress={() => navigation.goBack()}>
      <Banner kind="info" message={`Your answers are never shown to anyone, not even after a match. They are read by ${whoReads} to find people you would click with.`} />
      {about?.questions.map((question) => (
        <TextField key={question.key} label={question.question} placeholder={question.hint} value={answers[question.key] ?? ""}
          onChangeText={(text) => setAnswers({ ...answers, [question.key]: text })} multiline maxLength={about.max_characters}
          style={styles.answer} />
      ))}
      {problem && <Banner kind="error" message={problem} />}
      {about && <Text style={styles.counter}>{Object.values(answers).join("").length} characters written</Text>}
      <Button title="Save" onPress={save} loading={isSaving} disabled={!about} />
    </AuthFormLayout>
  );
}

const styles = StyleSheet.create({
  answer: { minHeight: 96, textAlignVertical: "top" }, // room for a paragraph
  counter: { ...typography.small, color: colors.textMuted, textAlign: "right", marginBottom: spacing.md },
});
