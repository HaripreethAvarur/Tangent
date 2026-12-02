// The typing area at the bottom of a chat: a growing text box and a round send button.

import { Ionicons } from "@expo/vector-icons"; // send arrow
import * as Haptics from "expo-haptics"; // tap feel
import { LinearGradient } from "expo-linear-gradient"; // send button
import { ActivityIndicator, Pressable, StyleSheet, TextInput, View } from "react-native"; // building blocks

import { colors, gradients, radius, spacing, typography } from "../../theme/theme"; // design system

type Props = { draft: string; onChangeDraft: (text: string) => void; onSend: () => void; isSending: boolean };

export function ChatInputBar({ draft, onChangeDraft, onSend, isSending }: Props) {
  const canSend = draft.trim().length > 0 && !isSending;
  return (
    <View style={styles.bar}>
      <TextInput style={styles.input} value={draft} onChangeText={onChangeDraft} placeholder="Message"
        placeholderTextColor={colors.textFaint} maxLength={500} multiline accessibilityLabel="Message" />
      <Pressable disabled={!canSend} accessibilityRole="button" accessibilityLabel="Send message" onPress={() => { Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light); onSend(); }}>
        <LinearGradient colors={canSend ? gradients.brand : [colors.border, colors.border]} style={styles.send}>
          {isSending ? <ActivityIndicator color={colors.white} /> : <Ionicons name="arrow-up" size={22} color={colors.white} />}
        </LinearGradient>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  bar: { flexDirection: "row", alignItems: "flex-end", gap: spacing.sm, paddingHorizontal: spacing.md, paddingVertical: spacing.sm,
    backgroundColor: colors.surface, borderTopWidth: 1, borderTopColor: colors.border },
  input: { flex: 1, ...typography.body, color: colors.text, maxHeight: 120, minHeight: 42, paddingHorizontal: spacing.md,
    paddingVertical: 10, borderRadius: radius.xl, backgroundColor: colors.background },
  send: { width: 42, height: 42, borderRadius: 21, alignItems: "center", justifyContent: "center" },
});
