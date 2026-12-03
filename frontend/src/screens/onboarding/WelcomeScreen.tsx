// The first screen a new person sees: what Tangent is, in three lines, and the way in.

import { Ionicons } from "@expo/vector-icons"; // feature icons
import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { LinearGradient } from "expo-linear-gradient"; // brand background
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native"; // building blocks
import { SafeAreaView } from "react-native-safe-area-context"; // clear of the notch

import { Button } from "../../components/ui/Button"; // the two ways in
import { t } from "../../i18n/t"; // translations
import { AuthStackParams } from "../../navigation/navigation_types"; // screen names
import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system

const PROMISES = [ // the three things that make Tangent different
  { icon: "people-outline" as const, text: t("welcome.promiseBuzz") },
  { icon: "lock-closed-outline" as const, text: t("welcome.promiseConsent") },
  { icon: "eye-off-outline" as const, text: t("welcome.promiseLocation") },
];

export function WelcomeScreen({ navigation }: NativeStackScreenProps<AuthStackParams, "Welcome">) {
  return (
    <LinearGradient colors={gradients.backgroundHero} style={styles.fill}>
      <SafeAreaView style={styles.fill}>
        <ScrollView contentContainerStyle={styles.content}>{/* scrolls on small phones or large text */}
          <View style={styles.top}>
            <View style={styles.logo}><Ionicons name="radio" size={36} color={colors.brand} /></View>
            <Text style={styles.name} accessibilityRole="header">Tangent</Text>
            <Text style={styles.tagline}>{t("welcome.tagline")}</Text>
          </View>
          <View style={styles.promises}>
            {PROMISES.map((promise) => (
              <View key={promise.text} style={styles.promise}>
                <View style={styles.promiseIcon}><Ionicons name={promise.icon} size={20} color={colors.white} /></View>
                <Text style={styles.promiseText}>{promise.text}</Text>
              </View>
            ))}
          </View>
          <View style={styles.actions}>
            <Button title={t("welcome.createAccount")} variant="onBrand" onPress={() => navigation.navigate("Signup")} />
            <Pressable onPress={() => navigation.navigate("Login")} style={styles.loginLink} accessibilityRole="button" hitSlop={8}>
              <Text style={styles.loginText}>{t("welcome.haveAccount")}</Text>
            </Pressable>
          </View>
        </ScrollView>
      </SafeAreaView>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1 },
  content: { flexGrow: 1, /* fills the screen, grows past it if needed */ padding: spacing.xxl, gap: spacing.xxl, justifyContent: "space-between" },
  top: { marginTop: spacing.xxl },
  logo: { width: 64, height: 64, borderRadius: radius.lg, backgroundColor: colors.white, alignItems: "center", justifyContent: "center" },
  name: { ...typography.hero, fontSize: 48, letterSpacing: -2, color: colors.white, marginTop: spacing.lg },
  tagline: { fontSize: 22, fontWeight: "600", color: colors.white, opacity: 0.92, marginTop: spacing.sm, lineHeight: 30 },
  promises: { gap: spacing.lg },
  promise: { flexDirection: "row", alignItems: "center", gap: spacing.md },
  promiseIcon: { width: 40, height: 40, borderRadius: radius.md, backgroundColor: "rgba(255,255,255,0.18)", alignItems: "center", justifyContent: "center" },
  promiseText: { ...typography.body, color: colors.white, flex: 1 },
  actions: { gap: spacing.sm },
  loginLink: { alignItems: "center", paddingVertical: spacing.md },
  loginText: { ...typography.bodyStrong, color: colors.white },
});
