// The radar: still rings and crosshairs, plus two rings that pulse outward only while discovery is live and on screen.

import { Ionicons } from "@expo/vector-icons"; // centre icon
import { LinearGradient } from "expo-linear-gradient"; // glowing centre
import { useEffect, useState } from "react"; // React tools
import { Animated, Easing, StyleSheet, View } from "react-native"; // built-in animation

import { useReduceMotion } from "../../components/useReduceMotion"; // respect "reduce motion"
import { colors, gradients } from "../../theme/theme"; // design system

const ORBITS = [76, 118, 160]; // sizes of the three still rings
const SIZE = 176; // overall size of the radar
const PULSE_MILLISECONDS = 2300; // one pulse from the centre to the edge

type Props = { isLive: boolean; animate: boolean }; // live: location is being shared; animate: screen visible and app open

export function RadarPulse({ isLive, animate }: Props) {
  const [progress] = useState(() => new Animated.Value(0)); // made once; goes 0 to 1 per pulse
  const reduceMotion = useReduceMotion();
  const shouldPulse = isLive && animate && !reduceMotion; // no motion when paused, hidden or reduce motion is on

  useEffect(() => {
    if (!shouldPulse) return;
    progress.setValue(0); // start each run from the centre
    const pulse = Animated.loop(Animated.timing(progress, {
      toValue: 1, duration: PULSE_MILLISECONDS, easing: Easing.out(Easing.cubic),
      useNativeDriver: true, isInteraction: false, // runs on the native side and never delays taps
    }));
    pulse.start();
    return () => pulse.stop(); // stop when paused, hidden or leaving
  }, [progress, shouldPulse]);

  return (
    <View style={styles.area}>
      <View style={styles.horizontal} />
      <View style={styles.vertical} />
      {ORBITS.map((size) => <View key={size} style={[styles.orbit, { width: size, height: size, borderRadius: size / 2 }]} />)}
      {shouldPulse && [0, 1].map((ring) => ( // the second ring starts a third of the way in
        <Animated.View key={ring} style={[styles.pulse, {
          opacity: progress.interpolate({ // fades in quickly, then out as it grows
            inputRange: ring === 0 ? [0, 0.12, 1] : [0, 0.35, 0.48, 1],
            outputRange: ring === 0 ? [0, 0.7, 0] : [0, 0, 0.4, 0],
          }),
          transform: [{ scale: progress.interpolate({ inputRange: ring === 0 ? [0, 1] : [0.35, 1], outputRange: [0.4, 1], extrapolate: "clamp" }) }],
        }]} />
      ))}
      <LinearGradient colors={isLive ? gradients.brand : gradients.radarIdle} style={styles.centre}>
        <Ionicons name={isLive ? "radio" : "navigate-outline"} size={28} color={colors.white} />
      </LinearGradient>
    </View>
  );
}

const styles = StyleSheet.create({
  area: { width: SIZE, height: SIZE, alignItems: "center", justifyContent: "center" },
  orbit: { position: "absolute", borderWidth: 1, borderColor: colors.radarOrbit },
  horizontal: { position: "absolute", width: SIZE, height: 1, backgroundColor: colors.radarLine },
  vertical: { position: "absolute", width: 1, height: SIZE, backgroundColor: colors.radarLine },
  pulse: { position: "absolute", width: SIZE, height: SIZE, borderRadius: SIZE / 2, borderWidth: 2, borderColor: colors.radarPulse },
  centre: { width: 60, height: 60, borderRadius: 30, borderWidth: 1, borderColor: colors.radarCentreEdge, alignItems: "center", justifyContent: "center" },
});
