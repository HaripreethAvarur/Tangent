// A pill-shaped interest tag with its icon. Tappable when onPress is given (the interest picker).

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import * as Haptics from "expo-haptics"; // selection click
import { Pressable, StyleSheet, Text } from "react-native"; // building blocks

import { iconForTag } from "../../theme/tag_icons"; // music -> musical-notes
import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

type Props = { tag: string; isChosen?: boolean; onPress?: () => void; small?: boolean };

export function Chip({ tag, isChosen = false, onPress, small = false }: Props) {
  const foreground = isChosen ? colors.white : colors.brand; // text and icon color
  function press(): void {
    Haptics.selectionAsync(); // the soft click iOS uses for pickers
    onPress?.();
  }
  return (
    <Pressable onPress={onPress ? press : undefined} disabled={!onPress} accessibilityLabel={tag}
      accessibilityRole={onPress ? "checkbox" : "text"} accessibilityState={onPress ? { checked: isChosen } : undefined}
      style={[styles.chip, small && styles.small, isChosen && styles.chosen]}>
      <Ionicons name={iconForTag(tag)} size={small ? 13 : 16} color={foreground} />
      <Text style={[small ? typography.small : typography.bodyStrong, { color: foreground }]}>{tag}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  chip: {
    flexDirection: "row", alignItems: "center", gap: spacing.xs, paddingVertical: spacing.sm, paddingHorizontal: spacing.md,
    borderRadius: radius.pill, backgroundColor: colors.brandSoft, borderWidth: 1.5, borderColor: colors.brandSoft,
  },
  small: { paddingVertical: 4, paddingHorizontal: spacing.sm },
  chosen: { backgroundColor: colors.brand, borderColor: colors.brand },
});
