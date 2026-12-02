// A card on Discover inviting people to write about themselves, shown only until they do.

import { Ionicons } from "@expo/vector-icons"; // icon
import { NavigationProp, ParamListBase, useFocusEffect, useNavigation } from "@react-navigation/native"; // open the screen
import { useCallback, useState } from "react"; // React tools
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { Card } from "../../components/ui/Card"; // the panel
import { useAuth } from "../../context/AuthContext"; // token
import { getAbout } from "../../server_calls/about_calls"; // have I written anything?
import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

export function AboutYouPrompt() {
  const { loginToken } = useAuth();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const [hasWritten, setHasWritten] = useState<boolean>(true); // hidden until we know
  useFocusEffect(useCallback(() => {
    getAbout(loginToken).then((about) => setHasWritten(Object.keys(about.answers).length > 0)).catch(() => undefined);
  }, [loginToken]));
  if (hasWritten) return null;
  return (
    <Pressable onPress={() => navigation.navigate("AboutYou")} accessibilityRole="button" accessibilityLabel="Write about yourself for better matches">
      <Card style={styles.card}>
        <View style={styles.icon}><Ionicons name="create-outline" size={22} color={colors.white} /></View>
        <View style={styles.text}>
          <Text style={styles.title}>Better matches, in your own words</Text>
          <Text style={styles.body}>Answer a few questions and meet people who mean the same things, not just pick the same tags.</Text>
        </View>
        <Ionicons name="chevron-forward" size={20} color={colors.textFaint} />
      </Card>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: { flexDirection: "row", alignItems: "center", gap: spacing.md, borderWidth: 1.5, borderColor: colors.brandSoft },
  icon: { width: 44, height: 44, borderRadius: radius.md, backgroundColor: colors.accent, alignItems: "center", justifyContent: "center" },
  text: { flex: 1 },
  title: { ...typography.bodyStrong, color: colors.text },
  body: { ...typography.small, color: colors.textMuted, marginTop: 2 },
});
