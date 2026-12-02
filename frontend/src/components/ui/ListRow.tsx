// One row in a list of people: avatar, name, a muted second line, and something on the right.

import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, spacing, typography } from "../../theme/theme"; // design system
import { Avatar } from "./Avatar"; // the round initial

type Props = {
  name: string;
  subtitle?: string; // for example the last message
  subtitleIsBold?: boolean; // unread messages stand out
  right?: React.ReactNode; // time, badge or buttons
  onPress?: () => void;
  onLongPress?: () => void;
};

export function ListRow({ name, subtitle, subtitleIsBold, right, onPress, onLongPress }: Props) {
  return (
    <Pressable onPress={onPress} onLongPress={onLongPress} accessibilityRole={onPress ? "button" : undefined}
      accessibilityLabel={subtitle ? `${name}, ${subtitle}` : name} style={({ pressed }) => [styles.row, pressed && onPress && styles.pressed]}>
      <Avatar name={name} />
      <View style={styles.text}>
        <Text style={styles.name} numberOfLines={1}>{name}</Text>
        {subtitle !== undefined && (
          <Text style={[styles.subtitle, subtitleIsBold && styles.bold]} numberOfLines={1}>{subtitle}</Text>
        )}
      </View>
      {right}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: spacing.md, paddingVertical: spacing.md },
  pressed: { opacity: 0.6 },
  text: { flex: 1 },
  name: { ...typography.bodyStrong, color: colors.text },
  subtitle: { ...typography.small, color: colors.textMuted, marginTop: 2 },
  bold: { color: colors.text, fontWeight: "700" },
});
