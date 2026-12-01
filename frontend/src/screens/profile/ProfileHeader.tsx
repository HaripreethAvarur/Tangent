// The gradient header on the Profile tab: big avatar, first name and email.

import { LinearGradient } from "expo-linear-gradient"; // brand background
import { StyleSheet, Text } from "react-native"; // building blocks

import { Avatar } from "../../components/ui/Avatar"; // big avatar
import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system

export function ProfileHeader({ firstName, email }: { firstName: string; email: string }) {
  return (
    <LinearGradient colors={gradients.brand} style={styles.header}>
      <Avatar name={firstName} size={76} />
      <Text style={styles.name}>{firstName}</Text>
      <Text style={styles.email}>{email}</Text>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  header: { borderRadius: radius.xl, padding: spacing.xl, alignItems: "center", gap: spacing.xs, marginTop: spacing.sm },
  name: { ...typography.title, color: colors.white, marginTop: spacing.sm },
  email: { ...typography.body, color: colors.white, opacity: 0.85 },
});
