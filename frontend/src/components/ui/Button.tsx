// The one button used everywhere: primary (gradient), secondary (outlined), ghost (text only) or danger.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import * as Haptics from "expo-haptics"; // a light tap felt in the hand
import { LinearGradient } from "expo-linear-gradient"; // the brand gradient
import { useState } from "react"; // React tools
import { ActivityIndicator, Animated, Pressable, StyleSheet, Text, View, ViewStyle } from "react-native"; // building blocks

import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system
import { useReduceMotion } from "../useReduceMotion"; // respect "reduce motion"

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
  const reduceMotion = useReduceMotion();
  const [scale] = useState(() => new Animated.Value(1)); // made once; 1 is full size
  const isBlocked = disabled || loading; // no taps while busy or disabled
  const textColor = variant === "primary" ? colors.white : variant === "danger" ? colors.danger : colors.brand;
  const content = ( // icon or spinner, then the text
    <View style={styles.row}>
      {loading ? <ActivityIndicator color={textColor} /> : icon && <Ionicons name={icon} size={18} color={textColor} />}
      <Text style={[typography.bodyStrong, styles.label, { color: textColor }]}>{title}</Text>
    </View>
  );
  function animatePress(toValue: number): void {
    if (reduceMotion) return; // stays still with reduce motion on
    Animated.spring(scale, { toValue, damping: 20, stiffness: 320, mass: 0.65, useNativeDriver: true }).start(); // a quick, soft spring
  }

  function press(): void {
    void Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light).catch(() => undefined); // small tap feel; can fail quietly
    onPress();
  }
  return (
    <Pressable onPress={press} onPressIn={() => animatePress(0.97)} onPressOut={() => animatePress(1)} /* shrink slightly while held */ disabled={isBlocked} accessibilityRole="button" accessibilityLabel={title}
      accessibilityState={{ disabled: !!isBlocked, busy: !!loading }} style={({ pressed }) => [{ opacity: isBlocked ? 0.5 : pressed ? 0.85 : 1 }, style]}>
      <Animated.View style={{ transform: [{ scale: reduceMotion ? 1 : scale }] }}>
        {variant === "primary" ? (
          <LinearGradient colors={gradients.brand} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={[styles.base, compact && styles.compact]}>{content}</LinearGradient>
        ) : (
          <View style={[styles.base, compact && styles.compact, variant === "secondary" && styles.outlined, variant === "danger" && styles.dangerBox, variant === "onBrand" && styles.white]}>{content}</View>
        )}
      </Animated.View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: { minHeight: 52, borderRadius: radius.lg, paddingHorizontal: spacing.xl, alignItems: "center", justifyContent: "center" },
  row: { flexDirection: "row", alignItems: "center", gap: spacing.sm, flexShrink: 1 },
  label: { flexShrink: 1, textAlign: "center" }, // long titles wrap instead of overflowing
  compact: { minHeight: 44, /* the smallest comfortable tap target */ paddingHorizontal: spacing.md, borderRadius: radius.md },
  outlined: { borderWidth: 1.5, borderColor: colors.brand, backgroundColor: colors.surface },
  dangerBox: { backgroundColor: colors.dangerSoft },
  white: { backgroundColor: colors.white },
});
