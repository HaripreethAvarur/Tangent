// "Your own topics": a title and an answer per topic, with remove buttons and an "Add a topic" button (up to the limit).

import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { Button } from "../../components/ui/Button"; // add a topic
import { TextField } from "../../components/ui/TextField"; // title and answer
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { OwnTopic } from "./own_topics"; // the topic shape

type Props = { topics: OwnTopic[]; onChange: (topics: OwnTopic[]) => void; maxTopics: number; maxCharacters: number };

export function OwnTopicsEditor({ topics, onChange, maxTopics, maxCharacters }: Props) {
  function update(position: number, change: Partial<OwnTopic>): void { // edit one topic, keep the rest
    onChange(topics.map((topic, index) => (index === position ? { ...topic, ...change } : topic)));
  }
  return (
    <View style={styles.section}>
      <Text style={styles.heading}>Your own topics</Text>
      <Text style={styles.muted}>Anything the questions miss: a hobby, a cause, a project, a place. Up to {maxTopics}.</Text>
      {topics.map((topic, position) => (
        <View key={position} style={styles.topic}>
          <View style={styles.row}>
            <View style={styles.flex}>
              <TextField label={`Topic ${position + 1}`} placeholder="For example: Formula 1, learning Japanese" value={topic.title}
                onChangeText={(title) => update(position, { title })} maxLength={60} />
            </View>
            <Pressable accessibilityRole="button" accessibilityLabel={`Remove topic ${position + 1}`} hitSlop={8}
              onPress={() => onChange(topics.filter((_, index) => index !== position))}>
              <Text style={styles.remove}>Remove</Text>
            </Pressable>
          </View>
          <TextField label="What would you like to say about it?" placeholder="Write as much as you like." value={topic.answer}
            onChangeText={(answer) => update(position, { answer })} multiline maxLength={maxCharacters} style={styles.answer} />
        </View>
      ))}
      {topics.length < maxTopics && (
        <Button title="Add a topic" icon="add-circle-outline" variant="secondary" compact onPress={() => onChange([...topics, { title: "", answer: "" }])} />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  section: { gap: spacing.md, marginTop: spacing.md },
  heading: { ...typography.heading, color: colors.text },
  muted: { ...typography.small, color: colors.textMuted },
  topic: { gap: spacing.sm, paddingTop: spacing.sm, borderTopWidth: 1, borderTopColor: colors.border }, // a line between topics
  row: { flexDirection: "row", alignItems: "flex-end", gap: spacing.md },
  flex: { flex: 1 },
  remove: { ...typography.bodyStrong, color: colors.danger, paddingBottom: spacing.lg },
  answer: { minHeight: 96, textAlignVertical: "top" }, // room for a paragraph
});
