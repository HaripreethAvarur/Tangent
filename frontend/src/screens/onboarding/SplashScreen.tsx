// Shown while the app checks the saved login. If the server cannot be reached, offers to try again.

import { Ionicons } from "@expo/vector-icons"; // logo icon
import { LinearGradient } from "expo-linear-gradient"; // brand background
import { ActivityIndicator, StyleSheet, Text, View } from "react-native"; // building blocks

import { Button } from "../../components/ui/Button"; // retry
import { useAuth } from "../../context/AuthContext"; // start-up state
import { colors, gradients, spacing, typography } from "../../theme/theme"; // design system

export function SplashScreen() {
  const { startupProblem, retry } = useAuth();
  return (
    <LinearGradient colors={gradients.brand} style={styles.screen}>
      <View style={styles.logo}><Ionicons name="radio" size={44} color={colors.brand} /></View>
      <Text style={styles.name}>Tangent</Text>
      {startupProblem ? (
        <View style={styles.problem}>
          <Text style={styles.problemText}>{startupProblem}</Text>
          <Button title="Try again" icon="refresh" variant="onBrand" onPress={retry} />
        </View>
      ) : (
        <View style={styles.problem}>
          <ActivityIndicator color={colors.white} />
          <Text style={styles.hint}>Connecting. The first start can take up to a minute.</Text>
        </View>
      )}
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, alignItems: "center", justifyContent: "center", padding: spacing.xl },
  logo: { width: 88, height: 88, borderRadius: 28, backgroundColor: colors.white, alignItems: "center", justifyContent: "center" },
  name: { ...typography.hero, color: colors.white, marginTop: spacing.lg },
  problem: { marginTop: spacing.xxl, gap: spacing.md, alignItems: "center" },
  problemText: { ...typography.body, color: colors.white, textAlign: "center" },
  hint: { ...typography.small, color: colors.white, opacity: 0.8, textAlign: "center" },
});
