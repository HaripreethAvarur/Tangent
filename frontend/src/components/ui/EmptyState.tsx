// What a list shows when it has nothing yet: a friendly icon, a title, a hint, and optionally a button.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import { StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, radius, spacing, typography } from "../../theme/theme"; // design system
import { Button } from "./Button"; // optional action

type IconName = React.ComponentProps<typeof Ionicons>["name"];

type Props = { icon: IconName; title: string; message: string; actionTitle?: string; onAction?: () => void };

export function EmptyState({ icon, title, message, actionTitle, onAction }: Props) {
  return (
    <View style={styles.wrapper}>
      <View style={styles.iconCircle}>
        <Ionicons name={icon} size={30} color={colors.brand} />
      </View>
      <Text style={styles.title}>{title}</Text>
      <Text style={styles.message}>{message}</Text>
      {actionTitle && onAction && <Button title={actionTitle} onPress={onAction} variant="secondary" style={styles.action} />}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { alignItems: "center", paddingVertical: spacing.xxl, paddingHorizontal: spacing.xl },
  iconCircle: { width: 64, height: 64, borderRadius: radius.pill, backgroundColor: colors.brandSoft, alignItems: "center", justifyContent: "center" },
  title: { ...typography.heading, color: colors.text, marginTop: spacing.lg, textAlign: "center" },
  message: { ...typography.body, color: colors.textMuted, marginTop: spacing.xs, textAlign: "center" },
  action: { marginTop: spacing.lg },
});
