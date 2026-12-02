// Shared frame for the sign up and login forms: back arrow, title, the form, and a link at the bottom.

import { Ionicons } from "@expo/vector-icons"; // back arrow
import { Pressable, StyleSheet, Text } from "react-native"; // building blocks
import { KeyboardAwareScrollView } from "react-native-keyboard-controller"; // scrolls the focused field above the keyboard
import { SafeAreaView } from "react-native-safe-area-context"; // clear of the notch

import { colors, spacing, typography } from "../../theme/theme"; // design system

type Props = {
  title: string;
  subtitle: string;
  onBack: () => void;
  footerText: string; // "Already have an account?"
  footerAction: string; // "Log in"
  onFooterPress: () => void;
  children: React.ReactNode; // the fields and the main button
};

export function AuthFormLayout({ title, subtitle, onBack, footerText, footerAction, onFooterPress, children }: Props) {
  return (
    <SafeAreaView style={styles.safe}>
      <KeyboardAwareScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled" bottomOffset={24}>
          <Pressable onPress={onBack} hitSlop={12} style={styles.back} accessibilityRole="button" accessibilityLabel="Back">
            <Ionicons name="chevron-back" size={28} color={colors.text} />
          </Pressable>
          <Text style={styles.title}>{title}</Text>
          <Text style={styles.subtitle}>{subtitle}</Text>
          {children}
          <Pressable onPress={onFooterPress} style={styles.footer} hitSlop={8}>
            <Text style={styles.footerText}>{footerText} <Text style={styles.footerAction}>{footerAction}</Text></Text>
          </Pressable>
      </KeyboardAwareScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.xl, flexGrow: 1 },
  back: { marginLeft: -spacing.sm, marginBottom: spacing.lg, alignSelf: "flex-start" },
  title: { ...typography.title, color: colors.text },
  subtitle: { ...typography.body, color: colors.textMuted, marginTop: spacing.xs, marginBottom: spacing.xl },
  footer: { marginTop: spacing.xl, alignItems: "center" },
  footerText: { ...typography.body, color: colors.textMuted },
  footerAction: { color: colors.brand, fontWeight: "700" },
});
