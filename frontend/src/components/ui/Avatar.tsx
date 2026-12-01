// A round avatar with the person's first initial on a color picked from their name (same name, same color).

import { StyleSheet, Text, View } from "react-native"; // building blocks

import { colors } from "../../theme/theme"; // design system

const AVATAR_COLORS = ["#5B4BFF", "#FF5C8A", "#14B8A6", "#F59E0B", "#3B82F6", "#8B5CF6", "#EF4444", "#10B981"];

function colorForName(name: string): string {
  const letterTotal = [...name].reduce((total, letter) => total + letter.charCodeAt(0), 0); // simple stable number
  return AVATAR_COLORS[letterTotal % AVATAR_COLORS.length];
}

type Props = { name: string; size?: number };

export function Avatar({ name, size = 44 }: Props) {
  return (
    <View style={[styles.circle, { width: size, height: size, borderRadius: size / 2, backgroundColor: colorForName(name) }]}>
      <Text style={[styles.initial, { fontSize: size * 0.42 }]}>{(name[0] ?? "?").toUpperCase()}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  circle: { alignItems: "center", justifyContent: "center" },
  initial: { color: colors.white, fontWeight: "700" },
});
