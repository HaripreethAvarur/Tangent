// The animated radar: three rings pulse outward from a glowing centre while discovery is on.

import { Ionicons } from "@expo/vector-icons"; // centre icon
import { LinearGradient } from "expo-linear-gradient"; // glowing centre
import { useEffect, useState } from "react"; // React tools
import { Animated, Easing, StyleSheet, View } from "react-native"; // built-in animation

import { useReduceMotion } from "../../components/useReduceMotion"; // respect "reduce motion"
import { colors, gradients } from "../../theme/theme"; // design system

const RING_COUNT = 3; // rings in flight at once
const PULSE_MILLISECONDS = 2400; // one ring takes this long to fade out
const SIZE = 220; // overall size of the radar

export function RadarPulse({ isActive }: { isActive: boolean }) {
  const [ringProgress] = useState(() => [...Array(RING_COUNT)].map(() => new Animated.Value(0))); // made once; 0 to 1 per ring
  const reduceMotion = useReduceMotion(); // with reduce motion on, the radar stays still

  useEffect(() => {
    if (!isActive || reduceMotion) return ringProgress.forEach((progress) => progress.setValue(0)); // still radar
    const loops = ringProgress.map((progress, ringNumber) => Animated.loop(Animated.sequence([
      Animated.delay((PULSE_MILLISECONDS / RING_COUNT) * ringNumber), // stagger the rings
      Animated.timing(progress, { toValue: 1, duration: PULSE_MILLISECONDS, easing: Easing.out(Easing.quad), useNativeDriver: true }),
    ])));
    loops.forEach((loop) => loop.start());
    return () => loops.forEach((loop) => loop.stop()); // stop animating when paused or leaving
  }, [isActive, reduceMotion, ringProgress]);

  return (
    <View style={styles.area}>
      {ringProgress.map((progress, ringNumber) => (
        <Animated.View key={ringNumber} style={[styles.ring, {
          opacity: progress.interpolate({ inputRange: [0, 1], outputRange: [0.45, 0] }), // fades as it grows
          transform: [{ scale: progress.interpolate({ inputRange: [0, 1], outputRange: [0.3, 1] }) }],
        }]} />
      ))}
      <LinearGradient colors={isActive ? gradients.buzz : [colors.textFaint, colors.textMuted]} style={styles.centre}>
        <Ionicons name={isActive ? "radio" : "pause"} size={38} color={colors.white} />
      </LinearGradient>
    </View>
  );
}

const styles = StyleSheet.create({
  area: { width: SIZE, height: SIZE, alignItems: "center", justifyContent: "center", alignSelf: "center" },
  ring: { position: "absolute", width: SIZE, height: SIZE, borderRadius: SIZE / 2, backgroundColor: colors.brand },
  centre: { width: 96, height: 96, borderRadius: 48, alignItems: "center", justifyContent: "center" },
});
