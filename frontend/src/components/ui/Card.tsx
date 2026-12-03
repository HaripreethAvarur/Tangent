// A white rounded panel with a soft shadow. Most content sits on cards.

import { StyleSheet, View, ViewStyle } from "react-native"; // building blocks

import { colors, radius, shadow, spacing } from "../../theme/theme"; // design system

type Props = { children: React.ReactNode; style?: ViewStyle | ViewStyle[] };

export function Card({ children, style }: Props) {
  return <View style={[styles.card, style]}>{children}</View>;
}

const styles = StyleSheet.create({
  card: { backgroundColor: colors.surface, borderRadius: radius.xl, borderWidth: 1, borderColor: colors.border, /* thin edge so cards stand out on any screen */ padding: spacing.lg, ...shadow.card },
});
