// The big card at the top of the Travel tab: which city I am in and how many friends are here.

import { Ionicons } from "@expo/vector-icons"; // plane icon
import { LinearGradient } from "expo-linear-gradient"; // brand background
import { StyleSheet, Text } from "react-native"; // building blocks

import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system

type Props = { isTravelling: boolean; cityLabel: string | null | undefined; friendCount: number };

export function TravelHero({ isTravelling, cityLabel, friendCount }: Props) {
  const title = isTravelling ? (cityLabel ? `You're in ${cityLabel}` : "Finding your city...") : "Travelling soon?";
  const text = isTravelling ? `${friendCount} friend${friendCount === 1 ? "" : "s"} here right now`
    : "Turn on travel mode and we will tell you which friends are in the same city.";
  return (
    <LinearGradient colors={gradients.brand} style={styles.hero}>
      <Ionicons name="airplane" size={28} color={colors.white} />
      <Text style={styles.title}>{title}</Text>
      <Text style={styles.text}>{text}</Text>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  hero: { borderRadius: radius.xl, padding: spacing.xl, gap: spacing.sm },
  title: { ...typography.heading, fontSize: 24, color: colors.white },
  text: { ...typography.body, color: colors.white, opacity: 0.9 },
});
