// The People tab: Chats (every connection) and Friends (requests and friends), refreshed as updates arrive.

import { NavigationProp, ParamListBase, useFocusEffect, useNavigation } from "@react-navigation/native"; // navigation
import { useCallback, useEffect, useState } from "react"; // React tools

import { Banner } from "../../components/ui/Banner"; // errors
import { Card } from "../../components/ui/Card"; // panel
import { Screen } from "../../components/ui/Screen"; // frame
import { SegmentedControl } from "../../components/ui/SegmentedControl"; // Chats | Friends
import { useAuth } from "../../context/AuthContext"; // token
import { useUpdates } from "../../context/UpdatesContext"; // refresh when something changes
import { answerFriendRequest, FriendsOverview, getFriends, removeFriend } from "../../server_calls/friend_calls";
import { ConnectedMatch, getConnectedMatches } from "../../server_calls/match_calls"; // connections
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { ChatsList } from "./ChatsList"; // the Chats segment
import { FriendsList } from "./FriendsList"; // the Friends segment

export function PeopleScreen() {
  const { loginToken } = useAuth();
  const { updates, checkNow } = useUpdates();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const [segment, setSegment] = useState<string>("chats");
  const [connections, setConnections] = useState<ConnectedMatch[]>([]);
  const [friends, setFriends] = useState<FriendsOverview>({ friends: [], incoming_requests: [] });
  const [problem, setProblem] = useState<string | null>(null);

  const load = useCallback(() => {
    Promise.all([getConnectedMatches(loginToken), getFriends(loginToken)])
      .then(([newConnections, newFriends]) => { setConnections(newConnections); setFriends(newFriends); setProblem(null); })
      .catch((error) => setProblem(problemMessage(error)));
  }, [loginToken]);
  useFocusEffect(load); // fresh when the tab opens
  useEffect(load, [load, updates?.unread_message_count, updates?.connection_ids.length, updates?.incoming_friend_request_count]); // and on news

  async function act(work: () => Promise<unknown>): Promise<void> {
    await work().catch((error) => setProblem(problemMessage(error)));
    load();
    checkNow(); // badges update at once
  }
  const openChat = (connectionId: number, firstName: string) => navigation.navigate("Chat", { connectionId, firstName });

  return (
    <Screen title="People" subtitle="Your connections and friends" onRefresh={load}>
      <SegmentedControl selectedKey={segment} onSelect={setSegment} segments={[
        { key: "chats", label: "Chats", count: updates?.unread_message_count },
        { key: "friends", label: "Friends", count: updates?.incoming_friend_request_count },
      ]} />
      {problem && <Banner kind="error" message={problem} />}
      <Card>
        {segment === "chats" ? (
          <ChatsList connections={connections} onDiscover={() => navigation.navigate("Discover")}
            onOpen={(connection) => openChat(connection.id, connection.other_first_name)} />
        ) : (
          <FriendsList overview={friends} onOpenChat={(friend) => openChat(friend.connection_id, friend.first_name)}
            onAnswer={(requestId, answer) => act(() => answerFriendRequest(loginToken, requestId, answer))}
            onRemove={(friend) => act(() => removeFriend(loginToken, friend.friendship_id))} />
        )}
      </Card>
    </Screen>
  );
}
