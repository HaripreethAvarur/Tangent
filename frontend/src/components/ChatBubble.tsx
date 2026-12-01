// One chat message: violet on the right if I sent it, white on the left if they did, with the time.

import { StyleSheet, Text, View } from "react-native"; // building blocks

import { ChatMessage } from "../server_calls/chat_calls"; // the message shape
import { colors, radius, shadow, spacing, typography } from "../theme/theme"; // design system

export function ChatBubble({ message }: { message: ChatMessage }) {
  const sentTime = new Date(message.created_at).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }); // "6:04 PM"
  const isMine = message.sent_by_me;
  return (
    <View style={[styles.bubble, isMine ? styles.mine : styles.theirs]}>
      <Text style={[typography.body, { color: isMine ? colors.white : colors.text }]}>{message.text}</Text>
      <Text style={[styles.time, { color: isMine ? colors.white : colors.textFaint }]}>{sentTime}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  bubble: { maxWidth: "80%", borderRadius: radius.lg, paddingVertical: spacing.sm, paddingHorizontal: spacing.md, marginVertical: 3 },
  mine: { alignSelf: "flex-end", backgroundColor: colors.brand, borderBottomRightRadius: 4 }, // tail towards me
  theirs: { alignSelf: "flex-start", backgroundColor: colors.surface, borderBottomLeftRadius: 4, ...shadow.card },
  time: { fontSize: 11, opacity: 0.75, marginTop: 2, alignSelf: "flex-end" },
});
