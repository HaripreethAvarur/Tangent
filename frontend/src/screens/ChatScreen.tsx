// Chat with one connected person. New messages appear within 3 seconds.

import { useRef, useState } from "react"; // React tools for storing values
import { Button, FlatList, KeyboardAvoidingView, StyleSheet, Text, TextInput, View } from "react-native";

import { ChatBubble } from "../components/ChatBubble"; // one message
import { useCheckForMessagesEvery3Seconds } from "../repeating_tasks/useCheckForMessagesEvery3Seconds";
import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { ChatMessage, sendMessage } from "../server_calls/chat_calls"; // POST /chat/{match_id}/messages

type Props = { loginToken: string; matchId: number; otherFirstName: string; onBack: () => void };

export function ChatScreen({ loginToken, matchId, otherFirstName, onBack }: Props) {
  const { messages, checkForMessagesNow } = useCheckForMessagesEvery3Seconds(loginToken, matchId); // 3 second loop
  const [draft, setDraft] = useState<string>(""); // what is typed but not sent yet
  const [problem, setProblem] = useState<string | null>(null); // error from the server, if any
  const [isSending, setIsSending] = useState<boolean>(false); // stops double taps
  const messageList = useRef<FlatList<ChatMessage>>(null); // to scroll to the newest message

  async function sendDraft(): Promise<void> {
    if (!draft.trim()) return; // nothing to send
    setIsSending(true);
    try {
      await sendMessage(loginToken, matchId, draft.trim());
      setDraft(""); // clear the box
      setProblem(null);
      await checkForMessagesNow(); // show my message straight away instead of waiting 3 seconds
    } catch (error) {
      setProblem((error as ServerProblem).message);
    } finally {
      setIsSending(false);
    }
  }

  return (
    <KeyboardAvoidingView behavior="padding" style={styles.screen}>
      <View style={styles.header}>
        <Button title="Back" onPress={onBack} />
        <Text style={styles.title}>{otherFirstName}</Text>
      </View>
      <FlatList ref={messageList} data={messages} keyExtractor={(message) => String(message.id)}
        renderItem={({ item }) => <ChatBubble message={item} />}
        onContentSizeChange={() => messageList.current?.scrollToEnd()} // keep the newest message in view
        ListEmptyComponent={<Text style={styles.empty}>Say hi to {otherFirstName}!</Text>} />
      {problem && <Text style={styles.problem}>{problem}</Text>}
      <View style={styles.inputRow}>
        <TextInput style={styles.input} value={draft} onChangeText={setDraft} placeholder="Message" maxLength={500} multiline />
        <Button title={isSending ? "..." : "Send"} onPress={sendDraft} disabled={isSending || !draft.trim()} />
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: "#fff", paddingTop: 56, paddingHorizontal: 12, paddingBottom: 24 }, // clear of the notch
  header: { flexDirection: "row", alignItems: "center", marginBottom: 8 },
  title: { fontSize: 20, fontWeight: "bold", marginLeft: 8 },
  empty: { textAlign: "center", color: "#666", marginTop: 40 },
  problem: { color: "red", textAlign: "center", marginVertical: 4 },
  inputRow: { flexDirection: "row", alignItems: "center", borderTopWidth: 1, borderColor: "#eee", paddingTop: 8 },
  input: { flex: 1, borderWidth: 1, borderColor: "#ccc", borderRadius: 20, paddingHorizontal: 12, paddingVertical: 8, marginRight: 8, maxHeight: 100 },
});
