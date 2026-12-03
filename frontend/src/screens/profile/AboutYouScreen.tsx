// "About you": answer a few questions and add topics of your own, in your own words. People are matched by what they mean, not by keywords.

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
import { joinAnswers, OwnTopic, splitAnswers } from "./own_topics"; // own topics in and out of the saved answers
import { OwnTopicsEditor } from "./OwnTopicsEditor"; // the topics section

export function AboutYouScreen({ navigation }: NativeStackScreenProps<MainStackParams, "AboutYou">) {
  const { loginToken } = useAuth();
  const [about, setAbout] = useState<About | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({}); // the fixed questions
  const [topics, setTopics] = useState<OwnTopic[]>([]); // topics people added themselves
  const [problem, setProblem] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState<boolean>(false);
  useEffect(() => {
    getAbout(loginToken).then((loaded) => {
      const { fixed, topics: savedTopics } = splitAnswers(loaded.answers);
      setAbout(loaded); setAnswers(fixed); setTopics(savedTopics);
    }).catch((error) => setProblem(problemMessage(error)));
  }, [loginToken]);

  async function save(): Promise<void> {
    const everything = joinAnswers(answers, topics);
    if (typeof everything === "string") { setProblem(everything); return; } // something to fix first
    setIsSaving(true);
    try { await saveAbout(loginToken, everything); navigation.goBack(); } catch (error) { setProblem(problemMessage(error)); setIsSaving(false); }
  }

  const whoReads = about?.ai_service ? `a language model on the Tangent server and ${about.ai_service} (never with your name or contact details)` : "a language model on the Tangent server";
  const written = [...Object.values(answers), ...topics.map((topic) => topic.answer)].join("").length; // all characters written
  return (
    <AuthFormLayout title="About you" subtitle="Write as much as you like. We match people by what they mean, not by keywords. Everything is optional."
      onBack={() => navigation.goBack()} footerText="Prefer tags only?" footerAction="Leave these empty" onFooterPress={() => navigation.goBack()}>
      <Banner kind="info" message={`Your answers are never shown to anyone, not even after a match. They are read by ${whoReads} to find people you would click with.`} />
      <Text style={styles.tip}>Tip: rather talk than type? Tap the microphone on your keyboard and speak.</Text>
      {about?.questions.map((question) => (
        <TextField key={question.key} label={question.question} placeholder={question.hint} value={answers[question.key] ?? ""}
          onChangeText={(text) => setAnswers({ ...answers, [question.key]: text })} multiline maxLength={about.max_characters}
          style={styles.answer} />
      ))}
      {about && <OwnTopicsEditor topics={topics} onChange={setTopics} maxTopics={about.max_own_topics} maxCharacters={about.max_characters} />}
      {problem && <Banner kind="error" message={problem} />}
      {about && <Text style={styles.counter}>{written} characters written</Text>}
      <Button title="Save" onPress={save} loading={isSaving} disabled={!about} />
    </AuthFormLayout>
  );
}

const styles = StyleSheet.create({
  answer: { minHeight: 96, textAlignVertical: "top" }, // room for a paragraph
  tip: { ...typography.small, color: colors.textMuted }, // keyboard dictation works in every box, in Expo Go too
  counter: { ...typography.small, color: colors.textMuted, textAlign: "right", marginBottom: spacing.md },
});
