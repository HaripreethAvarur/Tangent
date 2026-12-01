// One chat message: blue on the right if I sent it, grey on the left if they did, with the time below.

import { StyleSheet, Text, View } from "react-native"; // building blocks

import { ChatMessage } from "../server_calls/chat_calls"; // the message shape

type Props = { message: ChatMessage };

export function ChatBubble({ message }: Props) {
  const sentTime = new Date(message.created_at).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }); // "6:04 PM"
  return (
    <View style={[styles.bubble, message.sent_by_me ? styles.mine : styles.theirs]}>
      <Text style={message.sent_by_me ? styles.myText : styles.theirText}>{message.text}</Text>
      <Text style={[styles.time, message.sent_by_me ? styles.myText : styles.theirText]}>{sentTime}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  bubble: { maxWidth: "80%", borderRadius: 16, paddingVertical: 8, paddingHorizontal: 12, marginVertical: 4 },
  mine: { alignSelf: "flex-end", backgroundColor: "#2563eb" }, // right side, blue
  theirs: { alignSelf: "flex-start", backgroundColor: "#e5e7eb" }, // left side, grey
  myText: { color: "#fff" },
  theirText: { color: "#111" },
  time: { fontSize: 11, opacity: 0.7, marginTop: 2 }, // small and faded
});
