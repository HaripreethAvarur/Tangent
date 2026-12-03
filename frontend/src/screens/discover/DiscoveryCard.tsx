// The radar card on Discover: live status, the radar, and the controls for location access and the discovery switch.

import { Ionicons } from "@expo/vector-icons"; // status icon
import { useIsFocused } from "@react-navigation/native"; // is this tab on screen
import { LinearGradient } from "expo-linear-gradient"; // dark hero background
import { Alert, Linking, Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { Banner } from "../../components/ui/Banner"; // problem message
import { Button } from "../../components/ui/Button"; // permission buttons
import { Card } from "../../components/ui/Card"; // panel
import { ToggleRow } from "../../components/ui/ToggleRow"; // the discovery switch
import { useLocationSharing } from "../../context/LocationContext"; // GPS and the switch
import { useAppIsActive } from "../../context/useAppIsActive"; // app in front or not
import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system
import { discoveryStatusText } from "./discovery_status_text"; // the words for each state
import { RadarPulse } from "./RadarPulse"; // the animated radar

export function DiscoveryCard() {
  const { hasLoadedPreference, isDiscoverable, isChangingDiscovery, permission, coordinates, lastSentAt, problem, setDiscoverable, askPermission } = useLocationSharing();
  const isFocused = useIsFocused(); // animate only while the Discover tab is visible
  const isActive = useAppIsActive(); // and only while the app is in front
  const hasPermission = permission === "granted";
  const { isLive, status, headline, detail } = discoveryStatusText({ hasLoadedPreference, hasPermission, isDiscoverable, problem, lastSentAt });

  function showTestingDetails(): void { // press and hold the radar: coordinates for scripts/fake_nearby_user.py
    Alert.alert("Testing details", coordinates ? `Latitude ${coordinates.latitude.toFixed(5)}\nLongitude ${coordinates.longitude.toFixed(5)}` : "No GPS reading yet");
  }
  function openSettings(): void { // location was refused: only the phone's settings can change that now
    void Linking.openSettings().catch(() => Alert.alert("Open Tangent in your device settings to allow location."));
  }

  return (
    <Card style={styles.card}>
      <LinearGradient colors={gradients.backgroundHero} start={{ x: 0.1, y: 0 }} end={{ x: 0.9, y: 1 }} style={styles.hero}>
        <View style={styles.status} accessibilityLiveRegion="polite">
          <Ionicons name={isLive ? "radio" : "ellipse-outline"} size={14} color={isLive ? colors.live : colors.onHeroText} />
          <Text style={styles.statusText}>{status}</Text>
        </View>
        <Pressable onLongPress={showTestingDetails} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
          <RadarPulse isLive={isLive} animate={isFocused && isActive} />
        </Pressable>
        <Text style={styles.headline} accessibilityRole="header">{headline}</Text>
        <Text style={styles.detail}>{detail}</Text>
      </LinearGradient>
      <View style={styles.controls}>
        {permission === "unknown" && <Button title="Allow location" icon="location-outline" onPress={askPermission} />}
        {permission === "denied" && <Button title="Open Settings" icon="settings-outline" variant="secondary" onPress={openSettings} />}
        {hasPermission && <ToggleRow icon="radio-outline" title="Discoverable" description="Match with people nearby who share your interests"
          value={isDiscoverable} onChange={setDiscoverable} disabled={isChangingDiscovery} />}
        {problem && <Banner kind="warning" message={problem} />}
      </View>
    </Card>
  );
}

const styles = StyleSheet.create({
  card: { padding: 0, overflow: "hidden" }, // the gradient fills the top edge to edge
  hero: { alignItems: "center", padding: spacing.xl, gap: spacing.sm },
  status: { flexDirection: "row", alignItems: "center", gap: spacing.sm, borderRadius: radius.pill, paddingVertical: 6, paddingHorizontal: spacing.md, backgroundColor: colors.heroPill },
  statusText: { ...typography.small, color: colors.white },
  headline: { ...typography.heading, fontSize: 24, color: colors.white, textAlign: "center" },
  detail: { ...typography.small, lineHeight: 20, color: colors.onHeroText, textAlign: "center", maxWidth: 310 },
  controls: { padding: spacing.lg, gap: spacing.md },
});
