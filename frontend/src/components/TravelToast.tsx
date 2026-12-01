// A small notice that drops in at the top: "Sam is in Chicago too!". Disappears after a few seconds.

import { Ionicons } from "@expo/vector-icons"; // icon
import * as Haptics from "expo-haptics"; // gentle tap
import { useEffect } from "react"; // React tool
import { Pressable, StyleSheet, Text } from "react-native"; // building blocks
import { useSafeAreaInsets } from "react-native-safe-area-context"; // below the notch

import { useTravel } from "../context/TravelContext"; // the notice text
import { colors, radius, shadow, spacing, typography } from "../theme/theme"; // design system

const SHOW_FOR_MILLISECONDS = 6_000; // long enough to read

export function TravelToast() {
  const { notice, clearNotice } = useTravel();
  const insets = useSafeAreaInsets();
  useEffect(() => {
    if (!notice) return;
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
    const timerId = setTimeout(clearNotice, SHOW_FOR_MILLISECONDS);
    return () => clearTimeout(timerId);
  }, [notice, clearNotice]);
  if (!notice) return null;
  return (
    <Pressable onPress={clearNotice} style={[styles.toast, { top: insets.top + spacing.sm }]}>
      <Ionicons name="airplane" size={20} color={colors.white} />
      <Text style={styles.text}>{notice}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  toast: { position: "absolute", left: spacing.lg, right: spacing.lg, flexDirection: "row", alignItems: "center", gap: spacing.sm,
    padding: spacing.md, borderRadius: radius.lg, backgroundColor: colors.text, ...shadow.lifted },
  text: { ...typography.bodyStrong, color: colors.white, flex: 1 },
});
