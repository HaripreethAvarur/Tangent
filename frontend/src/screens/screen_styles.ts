// Styles shared by every screen, so they all look the same.

import { StyleSheet } from "react-native"; // builds style objects React Native understands

export const screenStyles = StyleSheet.create({
  screen: { flex: 1, justifyContent: "center", padding: 24, backgroundColor: "#fff" }, // whole screen
  title: { fontSize: 28, fontWeight: "bold", marginBottom: 20, textAlign: "center" }, // big heading
  input: { borderWidth: 1, borderColor: "#ccc", borderRadius: 8, padding: 12, marginBottom: 12, fontSize: 16 },
  problem: { color: "red", marginVertical: 8, textAlign: "center" }, // error messages stand out
  centeredText: { textAlign: "center", marginBottom: 6 }, // normal lines of information
  gap: { height: 16 }, // empty space between groups of buttons
});
