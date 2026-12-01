// A card that slides up from the bottom over a dimmed screen. Used for the buzz and the reveal.

import { Modal, Pressable, StyleSheet, View } from "react-native"; // building blocks
import { useSafeAreaInsets } from "react-native-safe-area-context"; // clear of the home bar

import { colors, radius, shadow, spacing } from "../theme/theme"; // design system

type Props = { isVisible: boolean; onDismiss: () => void; children: React.ReactNode };

export function BottomSheet({ isVisible, onDismiss, children }: Props) {
  const insets = useSafeAreaInsets();
  return (
    <Modal visible={isVisible} transparent animationType="slide" onRequestClose={onDismiss}>
      <Pressable style={styles.dim} onPress={onDismiss} />
      <View style={[styles.sheet, { paddingBottom: insets.bottom + spacing.lg }]}>
        <View style={styles.handle} />
        {children}
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  dim: { flex: 1, backgroundColor: "rgba(10,10,30,0.45)" },
  sheet: { backgroundColor: colors.surface, borderTopLeftRadius: radius.xl, borderTopRightRadius: radius.xl, padding: spacing.xl, gap: spacing.md, ...shadow.lifted },
  handle: { alignSelf: "center", width: 40, height: 5, borderRadius: 3, backgroundColor: colors.border, marginBottom: spacing.sm },
});
