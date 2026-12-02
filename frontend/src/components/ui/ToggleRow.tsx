// A setting with an icon, a title, a one-line explanation and an on/off switch.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import * as Haptics from "expo-haptics"; // tap feel
import { StyleSheet, Switch, Text, View } from "react-native"; // building blocks

import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

type IconName = React.ComponentProps<typeof Ionicons>["name"];

type Props = { icon: IconName; title: string; description: string; value: boolean; onChange: (newValue: boolean) => void; disabled?: boolean };

export function ToggleRow({ icon, title, description, value, onChange, disabled }: Props) {
  return (
    <View style={styles.row}>
      <View style={[styles.iconBox, value && styles.iconBoxOn]}>
        <Ionicons name={icon} size={20} color={value ? colors.white : colors.brand} />
      </View>
      <View style={styles.text}>
        <Text style={styles.title}>{title}</Text>
        <Text style={styles.description}>{description}</Text>
      </View>
      <Switch value={value} disabled={disabled} accessibilityLabel={title} accessibilityHint={description} trackColor={{ true: colors.brand, false: colors.border }}
        onValueChange={(newValue) => { Haptics.selectionAsync(); onChange(newValue); }} />
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: spacing.md, paddingVertical: spacing.sm },
  iconBox: { width: 40, height: 40, borderRadius: radius.md, backgroundColor: colors.brandSoft, alignItems: "center", justifyContent: "center" },
  iconBoxOn: { backgroundColor: colors.brand },
  text: { flex: 1 },
  title: { ...typography.bodyStrong, color: colors.text },
  description: { ...typography.small, color: colors.textMuted, marginTop: 2 },
});
