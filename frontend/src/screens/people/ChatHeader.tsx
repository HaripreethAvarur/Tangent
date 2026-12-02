// The top of a chat: back arrow, avatar, name, what we share, and the friend button.

import { Ionicons } from "@expo/vector-icons"; // back arrow
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { Avatar } from "../../components/ui/Avatar"; // their initial
import { ConnectedMatch } from "../../server_calls/match_calls"; // shared tags and friend status
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { ChatSafetyMenu } from "./ChatSafetyMenu"; // report or block
import { FriendButton } from "./FriendButton"; // Add friend / Requested / Accept / Friends

type Props = { firstName: string; details: ConnectedMatch | null; onBack: () => void; onAskFriend: () => void };

export function ChatHeader({ firstName, details, onBack, onAskFriend }: Props) {
  return (
    <View style={styles.header}>
      <Pressable onPress={onBack} hitSlop={12} accessibilityRole="button" accessibilityLabel="Back"><Ionicons name="chevron-back" size={28} color={colors.text} /></Pressable>
      <Avatar name={firstName} size={38} />
      <View style={styles.text}>
        <Text style={styles.name}>{firstName}</Text>
        {details && <Text style={styles.tags} numberOfLines={1}>{details.why_you_might_click ?? (details.shared_tags.length ? `You both like ${details.shared_tags.join(", ")}` : "Matched by what you both wrote")}</Text>}
      </View>
      {details && <FriendButton status={details.friend_status} onAsk={onAskFriend} />}
      {details && <ChatSafetyMenu connectionId={details.id} firstName={firstName} />}
    </View>
  );
}

const styles = StyleSheet.create({
  header: { flexDirection: "row", alignItems: "center", gap: spacing.sm, padding: spacing.md,
    backgroundColor: colors.surface, borderBottomWidth: 1, borderBottomColor: colors.border },
  text: { flex: 1 },
  name: { ...typography.bodyStrong, color: colors.text },
  tags: { ...typography.small, color: colors.textMuted },
});
