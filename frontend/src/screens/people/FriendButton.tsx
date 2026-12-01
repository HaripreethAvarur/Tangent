// The friend action in a chat header. Connections are not friends until one asks and the other accepts.

import { Ionicons } from "@expo/vector-icons"; // check mark
import { StyleSheet, Text, View } from "react-native"; // building blocks

import { Button } from "../../components/ui/Button"; // actions
import { ConnectedMatch } from "../../server_calls/match_calls"; // friend_status
import { colors, spacing, typography } from "../../theme/theme"; // design system

type Props = { status: ConnectedMatch["friend_status"]; onAsk: () => void }; // asking back also accepts their request

export function FriendButton({ status, onAsk }: Props) {
  if (status === "friends") {
    return (
      <View style={styles.friends}>
        <Ionicons name="checkmark-circle" size={18} color={colors.success} />
        <Text style={styles.friendsText}>Friends</Text>
      </View>
    );
  }
  if (status === "request_sent") return <Button title="Requested" variant="ghost" compact disabled onPress={() => undefined} />;
  if (status === "request_received") return <Button title="Accept" icon="person-add" compact onPress={onAsk} />;
  return <Button title="Add friend" icon="person-add-outline" variant="secondary" compact onPress={onAsk} />;
}

const styles = StyleSheet.create({
  friends: { flexDirection: "row", alignItems: "center", gap: spacing.xs },
  friendsText: { ...typography.small, color: colors.success, fontWeight: "700" },
});
