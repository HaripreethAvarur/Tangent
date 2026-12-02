// The one button used everywhere: primary (gradient), secondary (outlined), ghost (text only) or danger.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import * as Haptics from "expo-haptics"; // a light tap felt in the hand
import { LinearGradient } from "expo-linear-gradient"; // the brand gradient
import { ActivityIndicator, Pressable, StyleSheet, Text, View, ViewStyle } from "react-native";

import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system

type IconName = React.ComponentProps<typeof Ionicons>["name"]; // any Ionicons icon name

type Props = {
  title: string;
  onPress: () => void;
  variant?: "primary" | "secondary" | "ghost" | "danger" | "onBrand"; // onBrand: white button on a gradient
  icon?: IconName; // optional icon before the text
  loading?: boolean; // shows a spinner and blocks taps
  disabled?: boolean;
  compact?: boolean; // smaller button for inside list rows
  style?: ViewStyle;
};

export function Button({ title, onPress, variant = "primary", icon, loading, disabled, compact, style }: Props) {
  const isBlocked = disabled || loading; // no taps while busy or disabled
  const textColor = variant === "primary" ? colors.white : variant === "danger" ? colors.danger : colors.brand;
  const content = ( // icon or spinner, then the text
    <View style={styles.row}>
      {loading ? <ActivityIndicator color={textColor} /> : icon && <Ionicons name={icon} size={18} color={textColor} />}
      <Text style={[typography.bodyStrong, { color: textColor }]}>{title}</Text>
    </View>
  );
  function press(): void {
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light); // small tap feel
    onPress();
  }
  return (
    <Pressable onPress={press} disabled={isBlocked} accessibilityRole="button" accessibilityLabel={title}
      accessibilityState={{ disabled: !!isBlocked, busy: !!loading }} style={({ pressed }) => [{ opacity: isBlocked ? 0.5 : pressed ? 0.85 : 1 }, style]}>
      {variant === "primary" ? (
        <LinearGradient colors={gradients.brand} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={[styles.base, compact && styles.compact]}>{content}</LinearGradient>
      ) : (
        <View style={[styles.base, compact && styles.compact, variant === "secondary" && styles.outlined, variant === "danger" && styles.dangerBox, variant === "onBrand" && styles.white]}>{content}</View>
      )}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: { minHeight: 52, borderRadius: radius.lg, paddingHorizontal: spacing.xl, alignItems: "center", justifyContent: "center" },
  row: { flexDirection: "row", alignItems: "center", gap: spacing.sm },
  compact: { minHeight: 36, paddingHorizontal: spacing.md, borderRadius: radius.md },
  outlined: { borderWidth: 1.5, borderColor: colors.brand, backgroundColor: colors.surface },
  dangerBox: { backgroundColor: colors.dangerSoft },
  white: { backgroundColor: colors.white },
});
