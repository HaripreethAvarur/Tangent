// One chat message: mine on the right in blue, theirs on the left in grey, with the time it was sent.

import { StyleSheet, Text, View } from "react-native"; // building blocks

import { ChatMessage } from "../server_calls/chat_calls"; // text, sent_by_me and time

type Props = { message: ChatMessage };

// "2026-11-30T00:48:58Z" becomes "7:48 PM" in the phone's own time zone.
function shortTime(createdAt: string): string {
  return new Date(createdAt).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
}

export function ChatBubble({ message }: Props) {
  const mine = message.sent_by_me; // decides the side and the colour
  return (
    <View style={[styles.bubble, mine ? styles.mine : styles.theirs]}>
      <Text style={mine ? styles.myText : styles.theirText}>{message.text}</Text>
      <Text style={[styles.time, mine ? styles.myText : styles.theirText]}>{shortTime(message.created_at)}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  bubble: { maxWidth: "80%", borderRadius: 16, paddingVertical: 8, paddingHorizontal: 12, marginBottom: 8 },
  mine: { alignSelf: "flex-end", backgroundColor: "#007aff" }, // right side
  theirs: { alignSelf: "flex-start", backgroundColor: "#e9e9eb" }, // left side
  myText: { color: "#fff", fontSize: 16 },
  theirText: { color: "#000", fontSize: 16 },
  time: { fontSize: 11, opacity: 0.7, marginTop: 2, textAlign: "right" }, // small, under the text
});
