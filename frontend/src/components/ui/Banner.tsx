// A coloured strip for information, warnings and errors, with an optional action link.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

const LOOKS = { // background, foreground and icon for each kind
  info: { background: colors.brandSoft, foreground: colors.brandDeep, icon: "information-circle" as const },
  success: { background: colors.successSoft, foreground: colors.success, icon: "checkmark-circle" as const },
  warning: { background: colors.warningSoft, foreground: colors.warning, icon: "alert-circle" as const },
  error: { background: colors.dangerSoft, foreground: colors.danger, icon: "close-circle" as const },
};

type Props = { kind: keyof typeof LOOKS; message: string; actionTitle?: string; onAction?: () => void };

export function Banner({ kind, message, actionTitle, onAction }: Props) {
  const look = LOOKS[kind];
  return (
    <View style={[styles.banner, { backgroundColor: look.background }]}>
      <Ionicons name={look.icon} size={20} color={look.foreground} />
      <Text style={[styles.message, { color: look.foreground }]}>{message}</Text>
      {actionTitle && onAction && (
        <Pressable onPress={onAction} hitSlop={8}>
          <Text style={[styles.action, { color: look.foreground }]}>{actionTitle}</Text>
        </Pressable>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  banner: { flexDirection: "row", alignItems: "center", gap: spacing.sm, padding: spacing.md, borderRadius: radius.md },
  message: { ...typography.small, flex: 1 },
  action: { ...typography.small, fontWeight: "700", textDecorationLine: "underline" },
});
