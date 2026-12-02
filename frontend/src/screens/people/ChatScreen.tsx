// A chat with one connection: header with the friend button, messages (checked every 3 seconds), and the input bar.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useCallback, useEffect, useRef, useState } from "react"; // React tools
import { FlatList, StyleSheet, Text } from "react-native"; // building blocks
import { useReanimatedKeyboardAnimation } from "react-native-keyboard-controller"; // keyboard height, frame by frame
import Animated, { useAnimatedStyle } from "react-native-reanimated"; // styles that change on the UI thread
import { SafeAreaView, useSafeAreaInsets } from "react-native-safe-area-context"; // clear of the notch and home bar

import { ChatBubble } from "../../components/ChatBubble"; // one message
import { useAuth } from "../../context/AuthContext"; // token
import { useUpdates } from "../../context/UpdatesContext"; // clear the unread badge
import { MainStackParams } from "../../navigation/navigation_types"; // screen names
import { useCheckForMessagesEvery3Seconds } from "../../repeating_tasks/useCheckForMessagesEvery3Seconds"; // polling
import { ChatMessage, sendMessage } from "../../server_calls/chat_calls"; // POST message
import { sendFriendRequest } from "../../server_calls/friend_calls"; // Add friend
import { ConnectedMatch, getConnectedMatches } from "../../server_calls/match_calls"; // header details
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { ChatInputBar } from "./ChatInputBar"; // typing area
import { ChatHeader } from "./ChatHeader"; // name, shared tags, friend button

export function ChatScreen({ route, navigation }: NativeStackScreenProps<MainStackParams, "Chat">) {
  const { connectionId, firstName } = route.params;
  const { loginToken } = useAuth();
  const { checkNow } = useUpdates();
  const { messages, checkForMessagesNow } = useCheckForMessagesEvery3Seconds(loginToken, connectionId);
  const [details, setDetails] = useState<ConnectedMatch | null>(null); // shared tags and friend status
  const [draft, setDraft] = useState<string>("");
  const [isSending, setIsSending] = useState<boolean>(false);
  const messageList = useRef<FlatList<ChatMessage>>(null);
  const safeArea = useSafeAreaInsets(); // differs per phone, so never hard-coded
  const keyboard = useReanimatedKeyboardAnimation(); // keyboard.height goes from 0 to minus the keyboard height
  // The input bar sits above whichever is taller, the keyboard or the home bar, and moves with the keyboard on every frame.
  const barSpace = useAnimatedStyle(() => ({ paddingBottom: Math.max(-keyboard.height.value, safeArea.bottom) }));

  const loadDetails = useCallback(() => {
    getConnectedMatches(loginToken).then((all) => setDetails(all.find((connection) => connection.id === connectionId) ?? null)).catch(() => undefined);
  }, [loginToken, connectionId]);
  useEffect(loadDetails, [loadDetails]);
  useEffect(() => { checkNow(); }, [messages.length, checkNow]); // reading clears the badge everywhere

  async function send(): Promise<void> {
    setIsSending(true);
    try { await sendMessage(loginToken, connectionId, draft.trim()); setDraft(""); await checkForMessagesNow(); }
    catch { /* keep the draft so nothing typed is lost; the person can tap send again */ }
    finally { setIsSending(false); }
  }

  return (
    <SafeAreaView style={styles.safe} edges={["top"]}>
      <ChatHeader firstName={firstName} details={details} onBack={() => navigation.goBack()}
        onAskFriend={() => sendFriendRequest(loginToken, connectionId).then(loadDetails).then(checkNow).catch(() => undefined)} />
      <FlatList ref={messageList} style={styles.safe} data={messages} keyExtractor={(message) => String(message.id)} contentContainerStyle={styles.list}
        renderItem={({ item }) => <ChatBubble message={item} />} onContentSizeChange={() => messageList.current?.scrollToEnd()}
        onLayout={() => messageList.current?.scrollToEnd({ animated: false })} // the keyboard made the list shorter
        ListEmptyComponent={<Text style={styles.empty}>You matched with {firstName}. Say hi and find each other nearby!</Text>} />
      <Animated.View style={[styles.bar, barSpace]}>
        <ChatInputBar draft={draft} onChangeDraft={setDraft} onSend={send} isSending={isSending} />
      </Animated.View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background },
  list: { padding: spacing.md, flexGrow: 1 },
  bar: { backgroundColor: colors.surface }, // white strip under the input bar, also behind the home bar
  empty: { ...typography.body, color: colors.textMuted, textAlign: "center", marginTop: spacing.xxl, paddingHorizontal: spacing.xl },
});
