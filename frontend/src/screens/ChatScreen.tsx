// Chat with one person I connected with. New messages are checked every 3 seconds.

import { useRef, useState } from "react"; // React tools for storing values
import { Button, FlatList, StyleSheet, Text, TextInput, View } from "react-native";
import { useReanimatedKeyboardAnimation } from "react-native-keyboard-controller"; // keyboard height, frame by frame
import Animated, { useAnimatedStyle } from "react-native-reanimated"; // styles that change on the UI thread
import { useSafeAreaInsets } from "react-native-safe-area-context"; // space taken by the notch and home bar

import { ChatBubble } from "../components/ChatBubble"; // one message
import { ChatHeader } from "../components/ChatHeader"; // Back, name and shared interests
import { useCheckForMessagesEvery3Seconds } from "../repeating_tasks/useCheckForMessagesEvery3Seconds";
import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { MAX_MESSAGE_CHARACTERS, sendChatMessage } from "../server_calls/chat_calls"; // POST /chat/{id}/messages
import { ConnectedMatch } from "../server_calls/match_calls"; // who I am chatting with
import { screenStyles } from "./screen_styles"; // shared look

type Props = { loginToken: string; connection: ConnectedMatch; onBack: () => void }; // onBack returns to the list

export function ChatScreen({ loginToken, connection, onBack }: Props) {
  const { messages, addMessage, problem } = useCheckForMessagesEvery3Seconds(loginToken, connection.id);
  const [draft, setDraft] = useState<string>(""); // what is typed in the box
  const [sendProblem, setSendProblem] = useState<string | null>(null); // why the last send failed, if it did
  const [isSending, setIsSending] = useState<boolean>(false); // stops double taps
  const messageList = useRef<FlatList>(null); // to scroll to the newest message
  const safeArea = useSafeAreaInsets(); // differs per phone, so never hard-coded
  const keyboard = useReanimatedKeyboardAnimation(); // keyboard.height goes from 0 to minus the keyboard height
  // Keep the message bar 12 points above whichever is taller: the keyboard, or the home bar when it is closed.
  // This runs on every animation frame on the UI thread, so the bar rises together with the keyboard.
  const bottomSpace = useAnimatedStyle(() => ({ paddingBottom: Math.max(-keyboard.height.value, safeArea.bottom) + 12 }));

  async function sendDraft(): Promise<void> {
    setIsSending(true);
    setSendProblem(null);
    try {
      addMessage(await sendChatMessage(loginToken, connection.id, draft.trim())); // show it straight away
      setDraft(""); // only clear the box once the message is saved
    } catch (error) {
      setSendProblem((error as ServerProblem).message); // the typed text stays, so it can be sent again
    }
    setIsSending(false);
  }

  return (
    <View style={styles.fullScreen}>
      <Animated.View style={[styles.screen, { paddingTop: safeArea.top + 8 }, bottomSpace]}>
        <ChatHeader connection={connection} onBack={onBack} />
        <FlatList ref={messageList} data={messages} keyExtractor={(message) => String(message.id)}
          renderItem={({ item }) => <ChatBubble message={item} />} style={styles.list}
          onContentSizeChange={() => messageList.current?.scrollToEnd({ animated: true })} // a new message arrived
          onLayout={() => messageList.current?.scrollToEnd({ animated: false })} // the keyboard made the list shorter
          ListEmptyComponent={<Text style={screenStyles.centeredText}>Say hi to {connection.other_first_name}!</Text>} />
        {(sendProblem ?? problem) && <Text style={screenStyles.problem}>{sendProblem ?? problem}</Text>}
        <View style={styles.inputRow}>
          <TextInput style={[screenStyles.input, styles.input]} placeholder="Message" value={draft}
            onChangeText={setDraft} maxLength={MAX_MESSAGE_CHARACTERS} multiline />
          <Button title="Send" onPress={sendDraft} disabled={isSending || draft.trim() === ""} />
        </View>
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  fullScreen: { flex: 1, backgroundColor: "#fff" },
  screen: { flex: 1, paddingHorizontal: 16 }, // top padding from the notch, bottom padding from bottomSpace
  list: { flex: 1, marginVertical: 8 }, // takes all the space between the header and the text box
  inputRow: { flexDirection: "row", alignItems: "center" }, // text box with Send on its right
  input: { flex: 1, marginBottom: 0, marginRight: 8, maxHeight: 120 }, // grows a little for long messages
});
