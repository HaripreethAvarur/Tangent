// Pick exactly one setting from a short list: a question, then each choice as a card with a radio button, a title and what it means.
// For switching between views, like "Chats | Friends", use SegmentedControl instead.

import { Ionicons } from "@expo/vector-icons"; // radio button icons
import * as Haptics from "expo-haptics"; // selection click
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

type Choice = { key: string; title: string; description: string };

type Props = { label: string; choices: Choice[]; selectedKey: string; onSelect: (key: string) => void };

export function ChoiceList({ label, choices, selectedKey, onSelect }: Props) {
  return (
    <View style={styles.list} accessibilityRole="radiogroup" accessibilityLabel={label}>
      <Text style={styles.label}>{label}</Text>
      {choices.map((choice) => {
        const isSelected = choice.key === selectedKey;
        return (
          <Pressable key={choice.key} style={[styles.card, isSelected && styles.selected]} accessibilityRole="radio"
            accessibilityState={{ checked: isSelected }} accessibilityLabel={choice.title} accessibilityHint={choice.description}
            onPress={() => { Haptics.selectionAsync(); onSelect(choice.key); }}>
            <Ionicons name={isSelected ? "radio-button-on" : "radio-button-off"} size={22} color={isSelected ? colors.brand : colors.textMuted} />
            <View style={styles.text}>
              <Text style={styles.title}>{choice.title}</Text>
              <Text style={styles.description}>{choice.description}</Text>
            </View>
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  list: { gap: spacing.sm },
  label: { ...typography.small, color: colors.textMuted },
  card: { flexDirection: "row", alignItems: "center", gap: spacing.md, padding: spacing.md, borderRadius: radius.md, borderWidth: 1.5, borderColor: colors.border, backgroundColor: colors.surface },
  selected: { borderColor: colors.brand, backgroundColor: colors.brandSoft },
  text: { flex: 1 },
  title: { ...typography.bodyStrong, color: colors.text },
  description: { ...typography.small, color: colors.textMuted, marginTop: 2 },
});
