// Friend requests waiting for me (accept or decline), then my friends (tap to chat, hold to remove).

import { Alert, StyleSheet, Text, View } from "react-native"; // building blocks

import { Button } from "../../components/ui/Button"; // accept and decline
import { EmptyState } from "../../components/ui/EmptyState"; // no friends yet
import { ListRow } from "../../components/ui/ListRow"; // one person
import { Friend, FriendsOverview } from "../../server_calls/friend_calls"; // shapes
import { colors, spacing, typography } from "../../theme/theme"; // design system

type Props = {
  overview: FriendsOverview;
  onAnswer: (requestId: number, answer: "accept" | "decline") => void;
  onOpenChat: (friend: Friend) => void;
  onRemove: (friend: Friend) => void;
};

export function FriendsList({ overview, onAnswer, onOpenChat, onRemove }: Props) {
  function confirmRemove(friend: Friend): void {
    Alert.alert(`Remove ${friend.first_name} as a friend?`, "You stay connected and can still chat. They will no longer see you in travel mode.",
      [{ text: "Cancel", style: "cancel" }, { text: "Remove", style: "destructive", onPress: () => onRemove(friend) }]);
  }
  return (
    <View style={styles.wrapper}>
      {overview.incoming_requests.length > 0 && <Text style={styles.section}>REQUESTS</Text>}
      {overview.incoming_requests.map((request) => (
        <ListRow key={request.request_id} name={request.first_name} subtitle="Wants to be friends"
          right={<View style={styles.buttons}>
            <Button title="Decline" variant="ghost" compact onPress={() => onAnswer(request.request_id, "decline")} />
            <Button title="Accept" compact onPress={() => onAnswer(request.request_id, "accept")} />
          </View>} />
      ))}
      <Text style={styles.section}>FRIENDS</Text>
      {overview.friends.length === 0 ? (
        <EmptyState icon="people-circle-outline" title="No friends yet"
          message="Connections are not friends automatically. Open a chat and tap Add friend to stay in touch, for example when travelling." />
      ) : overview.friends.map((friend) => (
        <ListRow key={friend.friendship_id} name={friend.first_name} subtitle="Tap to chat · hold to remove"
          onPress={() => onOpenChat(friend)} onLongPress={() => confirmRemove(friend)} />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { gap: spacing.xs },
  section: { ...typography.tiny, color: colors.textMuted, marginTop: spacing.md },
  buttons: { flexDirection: "row", gap: spacing.xs },
});
