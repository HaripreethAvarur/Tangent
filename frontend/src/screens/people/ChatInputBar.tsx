// The typing area at the bottom of a chat: a growing text box and a round send button.

import { Ionicons } from "@expo/vector-icons"; // send arrow
import * as Haptics from "expo-haptics"; // tap feel
import { LinearGradient } from "expo-linear-gradient"; // send button
import { ActivityIndicator, Pressable, StyleSheet, TextInput, View } from "react-native"; // building blocks
import { useSafeAreaInsets } from "react-native-safe-area-context"; // clear of the home bar

import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system

type Props = { draft: string; onChangeDraft: (text: string) => void; onSend: () => void; isSending: boolean };

export function ChatInputBar({ draft, onChangeDraft, onSend, isSending }: Props) {
  const insets = useSafeAreaInsets();
  const canSend = draft.trim().length > 0 && !isSending;
  return (
    <View style={[styles.bar, { paddingBottom: Math.max(insets.bottom, spacing.sm) }]}>
      <TextInput style={styles.input} value={draft} onChangeText={onChangeDraft} placeholder="Message"
        placeholderTextColor={colors.textFaint} maxLength={500} multiline />
      <Pressable disabled={!canSend} onPress={() => { Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light); onSend(); }}>
        <LinearGradient colors={canSend ? gradients.brand : [colors.border, colors.border]} style={styles.send}>
          {isSending ? <ActivityIndicator color={colors.white} /> : <Ionicons name="arrow-up" size={22} color={colors.white} />}
        </LinearGradient>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  bar: { flexDirection: "row", alignItems: "flex-end", gap: spacing.sm, paddingHorizontal: spacing.md, paddingTop: spacing.sm,
    backgroundColor: colors.surface, borderTopWidth: 1, borderTopColor: colors.border },
  input: { flex: 1, ...typography.body, color: colors.text, maxHeight: 120, minHeight: 42, paddingHorizontal: spacing.md,
    paddingVertical: 10, borderRadius: radius.xl, backgroundColor: colors.background },
  send: { width: 42, height: 42, borderRadius: 21, alignItems: "center", justifyContent: "center" },
});
