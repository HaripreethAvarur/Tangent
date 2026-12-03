// The frame of every main screen: safe from the notch, the app background, a big title, and scrolling.

import { RefreshControl, StyleSheet, Text, View } from "react-native"; // building blocks
import { KeyboardAwareScrollView } from "react-native-keyboard-controller"; // keeps typed fields above the keyboard
import { SafeAreaView } from "react-native-safe-area-context"; // keeps content clear of the notch and home bar

import { colors, spacing, typography } from "../../theme/theme"; // design system

type Props = {
  title?: string; // big title at the top
  subtitle?: string; // one muted line under the title
  right?: React.ReactNode; // optional button next to the title
  children: React.ReactNode;
  onRefresh?: () => void; // pull down to refresh, when given
  isRefreshing?: boolean;
  scroll?: boolean; // true by default; false for screens with their own list
};

export function Screen({ title, subtitle, right, children, onRefresh, isRefreshing = false, scroll = true }: Props) {
  const header = title ? (
    <View style={styles.header}>
      <View style={styles.headerText}>
        <Text style={styles.title} accessibilityRole="header">{title}</Text>
        {subtitle && <Text style={styles.subtitle}>{subtitle}</Text>}
      </View>
      {right}
    </View>
  ) : null;
  return (
    <SafeAreaView style={styles.safe} edges={["top"]}>
      {scroll ? (
        <KeyboardAwareScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled" bottomOffset={24}
          refreshControl={onRefresh ? <RefreshControl refreshing={isRefreshing} onRefresh={onRefresh} tintColor={colors.brand} /> : undefined}>
          {header}
          {children}
        </KeyboardAwareScrollView>
      ) : (
        <View style={[styles.content, styles.fill]}>{header}{children}</View>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background },
  content: { paddingHorizontal: spacing.xl, paddingTop: spacing.md, paddingBottom: spacing.xxl, gap: spacing.lg },
  fill: { flex: 1 },
  header: { flexDirection: "row", alignItems: "center", marginTop: spacing.sm, gap: spacing.md },
  headerText: { flex: 1 },
  title: { ...typography.title, color: colors.text },
  subtitle: { ...typography.body, color: colors.textMuted, marginTop: spacing.xs },
});
