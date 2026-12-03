// A card that slides up from the bottom over a dimmed screen. Used for the buzz and the reveal.

import { Modal, Pressable, ScrollView, StyleSheet, View } from "react-native"; // building blocks
import { useSafeAreaInsets } from "react-native-safe-area-context"; // clear of the home bar

import { colors, radius, shadow, spacing } from "../theme/theme"; // design system
import { useReduceMotion } from "./useReduceMotion"; // respect "reduce motion"

type Props = { isVisible: boolean; onDismiss: () => void; children: React.ReactNode };

export function BottomSheet({ isVisible, onDismiss, children }: Props) {
  const insets = useSafeAreaInsets();
  const reduceMotion = useReduceMotion();
  return (
    <Modal visible={isVisible} transparent animationType={reduceMotion ? "none" : "slide"} /* appears without sliding with reduce motion on */ onRequestClose={onDismiss}>
      <Pressable style={styles.dim} onPress={onDismiss} accessibilityRole="button" accessibilityLabel="Dismiss" />{/* tap the dimmed area to close */}
      <View style={[styles.sheet, { marginTop: insets.top, paddingBottom: insets.bottom }]} accessibilityViewIsModal>{/* screen readers stay inside the sheet */}
        <ScrollView bounces={false} contentContainerStyle={styles.content}>{/* scrolls on small phones or large text */}
          <View style={styles.handle} />
          {children}
        </ScrollView>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  dim: { flex: 1, backgroundColor: "rgba(10,10,30,0.45)" },
  content: { padding: spacing.xl, gap: spacing.md },
  sheet: { flexShrink: 1, /* never taller than the screen */ backgroundColor: colors.surface, borderTopLeftRadius: radius.xl, borderTopRightRadius: radius.xl, ...shadow.lifted },
  handle: { alignSelf: "center", width: 40, height: 5, borderRadius: 3, backgroundColor: colors.border, marginBottom: spacing.sm },
});
