// One tappable interest tag. Filled in blue when chosen, outlined when not.

import { Pressable, StyleSheet, Text } from "react-native"; // tappable area, styles, text

type Props = {
  tag: string; // for example "music"
  isChosen: boolean; // decides the colours
  onPress: () => void; // called when tapped
};

export function InterestTagButton({ tag, isChosen, onPress }: Props) {
  return (
    <Pressable onPress={onPress} style={[styles.tag, isChosen && styles.chosenTag]}>
      <Text style={isChosen ? styles.chosenText : styles.text}>{tag}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  tag: { borderWidth: 1, borderColor: "#2563eb", borderRadius: 16, paddingVertical: 6, paddingHorizontal: 12, margin: 4 },
  chosenTag: { backgroundColor: "#2563eb" }, // filled when chosen
  text: { color: "#2563eb" }, // blue text on white
  chosenText: { color: "#fff" }, // white text on blue
});
