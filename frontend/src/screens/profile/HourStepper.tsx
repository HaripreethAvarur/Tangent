// A time of day picked in half-hour steps with - and + buttons, for example "22:00".

import { Ionicons } from "@expo/vector-icons"; // minus and plus
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

const STEP_MINUTES = 30; // half an hour
const MINUTES_PER_DAY = 24 * 60;

type Props = { label: string; minute: number; onChange: (minute: number) => void };

export function HourStepper({ label, minute, onChange }: Props) {
  const clock = `${String(Math.floor(minute / 60)).padStart(2, "0")}:${String(minute % 60).padStart(2, "0")}`; // "22:00"
  const step = (direction: number) => onChange((minute + direction * STEP_MINUTES + MINUTES_PER_DAY) % MINUTES_PER_DAY);
  return (
    <View style={styles.row}>
      <Text style={styles.label}>{label}</Text>
      <Pressable onPress={() => step(-1)} hitSlop={8} accessibilityRole="button" accessibilityLabel={`${label} earlier`}>
        <Ionicons name="remove-circle-outline" size={28} color={colors.brand} />
      </Pressable>
      <Text style={styles.clock} accessibilityLabel={`${label} ${clock}`}>{clock}</Text>
      <Pressable onPress={() => step(1)} hitSlop={8} accessibilityRole="button" accessibilityLabel={`${label} later`}>
        <Ionicons name="add-circle-outline" size={28} color={colors.brand} />
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: spacing.md, paddingVertical: spacing.sm },
  label: { ...typography.bodyStrong, color: colors.text, flex: 1 },
  clock: { ...typography.heading, color: colors.text, minWidth: 64, textAlign: "center", backgroundColor: colors.brandSoft,
    borderRadius: radius.sm, paddingVertical: spacing.xs },
});
