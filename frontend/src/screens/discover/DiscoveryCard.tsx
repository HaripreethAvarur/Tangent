// The radar card: permission help, the discovery switch, and when my position was last shared.

import { Alert, Linking, Pressable, StyleSheet, Text } from "react-native"; // building blocks

import { Banner } from "../../components/ui/Banner"; // problems
import { Button } from "../../components/ui/Button"; // allow location
import { Card } from "../../components/ui/Card"; // the panel
import { ToggleRow } from "../../components/ui/ToggleRow"; // discovery switch
import { useLocationSharing } from "../../context/LocationContext"; // discovery state
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { RadarPulse } from "./RadarPulse"; // the animation

export function DiscoveryCard() {
  const { isDiscoverable, permission, coordinates, lastSentAt, problem, setDiscoverable, askPermission } = useLocationSharing();
  const isLive = isDiscoverable && permission === "granted"; // radar pulses only when really searching
  const headline = permission !== "granted" ? "Location needed" : isDiscoverable ? "Looking for people near you" : "Discovery paused";
  const detail = permission !== "granted" ? "Tangent needs your location while the app is open to find people nearby."
    : isDiscoverable ? `Last shared ${lastSentAt ? lastSentAt.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }) : "just now"}. Keep the app open.`
    : "Nobody can match with you. Your position was deleted from the server.";

  function showTestingDetails(): void { // long press: coordinates for the fake nearby user script
    Alert.alert("Testing details", coordinates ? `Latitude ${coordinates.latitude.toFixed(5)}\nLongitude ${coordinates.longitude.toFixed(5)}` : "No GPS reading yet");
  }

  return (
    <Card style={styles.card}>
      <Pressable onLongPress={showTestingDetails} delayLongPress={600}><RadarPulse isActive={isLive} /></Pressable>
      <Text style={styles.headline}>{headline}</Text>
      <Text style={styles.detail}>{detail}</Text>
      {permission === "unknown" && <Button title="Allow location" icon="location" onPress={askPermission} />}
      {permission === "denied" && <Button title="Open Settings" icon="settings-outline" variant="secondary" onPress={() => Linking.openSettings()} />}
      {permission === "granted" && (
        <ToggleRow icon="radio-outline" title="Discoverable" description="Others nearby with shared interests can be buzzed about you"
          value={isDiscoverable} onChange={setDiscoverable} />
      )}
      {problem && isDiscoverable && <Banner kind="warning" message={problem} />}
    </Card>
  );
}

const styles = StyleSheet.create({
  card: { gap: spacing.md, paddingTop: spacing.xl },
  headline: { ...typography.heading, color: colors.text, textAlign: "center" },
  detail: { ...typography.body, color: colors.textMuted, textAlign: "center", marginBottom: spacing.sm },
});
