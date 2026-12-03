// One row in a settings list: an icon in a soft circle, a title, a muted second line, and a chevron.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, spacing, typography } from "../../theme/theme"; // design system

type IconName = React.ComponentProps<typeof Ionicons>["name"];

type Props = {
  icon: IconName;
  title: string;
  subtitle?: string; // what the row does
  isDanger?: boolean; // red for destructive actions
  onPress: () => void;
};

export function SettingsRow({ icon, title, subtitle, isDanger, onPress }: Props) {
  const tint = isDanger ? colors.danger : colors.brand; // icon and title color
  return (
    <Pressable onPress={onPress} accessibilityRole="button" accessibilityLabel={subtitle ? `${title}, ${subtitle}` : title}
      style={({ pressed }) => [styles.row, pressed && styles.pressed]}>
      <View style={[styles.iconCircle, { backgroundColor: isDanger ? colors.dangerSoft : colors.brandSoft }]}>
        <Ionicons name={icon} size={20} color={tint} />
      </View>
      <View style={styles.text}>
        <Text style={[styles.title, isDanger && { color: colors.danger }]} numberOfLines={1}>{title}</Text>
        {subtitle !== undefined && <Text style={styles.subtitle} numberOfLines={2}>{subtitle}</Text>}
      </View>
      <Ionicons name="chevron-forward" size={18} color={colors.textMuted} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: spacing.md, paddingVertical: spacing.md },
  pressed: { opacity: 0.6 },
  iconCircle: { width: 36, height: 36, borderRadius: 18, alignItems: "center", justifyContent: "center" },
  text: { flex: 1 },
  title: { ...typography.bodyStrong, color: colors.text },
  subtitle: { ...typography.small, color: colors.textMuted, marginTop: 2 },
});
