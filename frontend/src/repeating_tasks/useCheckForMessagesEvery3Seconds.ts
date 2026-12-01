// While a chat is open, asks the server every 3 seconds for messages newer than the newest one we have.
// Sending the newest id (after_id) means each check only downloads new messages, not the whole chat.

import { useCallback, useEffect, useRef, useState } from "react"; // React tools

import { ChatMessage, getMessages } from "../server_calls/chat_calls"; // GET /chat/{match_id}/messages

const CHECK_EVERY_MILLISECONDS = 3_000; // 3 seconds

// What the chat screen gets back: every message so far, and a way to check right now (after sending).
type MessageCheckResult = { messages: ChatMessage[]; checkForMessagesNow: () => Promise<void> };

export function useCheckForMessagesEvery3Seconds(loginToken: string, matchId: number): MessageCheckResult {
  const [messages, setMessages] = useState<ChatMessage[]>([]); // oldest first
  const newestMessageId = useRef<number>(0); // 0 downloads the whole chat the first time
  const isChecking = useRef<boolean>(false); // two checks at once would download the same messages twice

  const checkForMessagesNow = useCallback(async (): Promise<void> => {
    if (isChecking.current) return; // the running check will bring the new messages
    isChecking.current = true;
    try {
      const newMessages = await getMessages(loginToken, matchId, newestMessageId.current);
      if (newMessages.length > 0) {
        newestMessageId.current = newMessages[newMessages.length - 1].id; // remember the newest
        setMessages((previous) => [...previous, ...newMessages]); // add to the end
      }
    } catch {
      // A missed check is fine: the next one comes in 3 seconds.
    } finally {
      isChecking.current = false;
    }
  }, [loginToken, matchId]);

  useEffect(() => {
    checkForMessagesNow(); // load the chat right away
    const timerId = setInterval(checkForMessagesNow, CHECK_EVERY_MILLISECONDS); // then keep checking
    return () => clearInterval(timerId); // stop when the chat closes
  }, [checkForMessagesNow]);

  return { messages, checkForMessagesNow };
  // v4: a WebSocket so messages arrive instantly instead of every 3 seconds.
}
