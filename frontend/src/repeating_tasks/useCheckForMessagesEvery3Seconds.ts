// While a chat is open, asks the server every 3 seconds for messages newer than the last one this phone has.
// v4 (roadmap): WebSocket chat, so new messages arrive without asking.

import { useEffect, useRef, useState } from "react"; // React tools for running code and storing values

import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { ChatMessage, getChatMessages } from "../server_calls/chat_calls"; // GET /chat/{id}/messages

const CHECK_EVERY_MILLISECONDS = 3_000; // 3 seconds

// What the chat screen gets back: every message so far, a way to add one I just sent, and any error.
type MessageCheckResult = { messages: ChatMessage[]; addMessage: (message: ChatMessage) => void; problem: string | null };

// Add new messages to the list, skipping any already there (a message I sent also comes back in the next check).
function mergeMessages(current: ChatMessage[], incoming: ChatMessage[]): ChatMessage[] {
  const knownIds = new Set(current.map((message) => message.id));
  const brandNew = incoming.filter((message) => !knownIds.has(message.id));
  return brandNew.length === 0 ? current : [...current, ...brandNew].sort((first, second) => first.id - second.id);
}

export function useCheckForMessagesEvery3Seconds(loginToken: string, matchId: number): MessageCheckResult {
  const [messages, setMessages] = useState<ChatMessage[]>([]); // oldest first
  const [problem, setProblem] = useState<string | null>(null); // shown under the chat when a check fails
  const lastMessageId = useRef<number>(0); // only ask for messages after this one

  function addMessages(incoming: ChatMessage[]): void {
    for (const message of incoming) lastMessageId.current = Math.max(lastMessageId.current, message.id);
    setMessages((current) => mergeMessages(current, incoming));
  }

  useEffect(() => {
    async function checkForMessagesOnce(): Promise<void> {
      try {
        addMessages(await getChatMessages(loginToken, matchId, lastMessageId.current));
        setProblem(null); // the connection is fine again
      } catch (error) {
        setProblem((error as ServerProblem).message); // for example "Cannot reach the server at ..."
      }
    }
    checkForMessagesOnce(); // load the chat right away
    const timerId = setInterval(checkForMessagesOnce, CHECK_EVERY_MILLISECONDS); // then keep checking
    return () => clearInterval(timerId); // stop when the chat screen closes
  }, [loginToken, matchId]);

  return { messages, addMessage: (message) => addMessages([message]), problem };
}
