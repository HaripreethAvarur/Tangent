// Every connection as a chat row: last message preview, its time, and an unread badge. Newest activity first.

import { StyleSheet, Text, View } from "react-native"; // building blocks

import { EmptyState } from "../../components/ui/EmptyState"; // no connections yet
import { ListRow } from "../../components/ui/ListRow"; // one chat
import { ConnectedMatch } from "../../server_calls/match_calls"; // connection shape
import { colors, spacing, typography } from "../../theme/theme"; // design system

type Props = { connections: ConnectedMatch[]; onOpen: (connection: ConnectedMatch) => void; onDiscover: () => void };

function preview(connection: ConnectedMatch): string {
  const message = connection.last_message;
  if (!message) return connection.shared_tags.length ? `You both like ${connection.shared_tags.join(", ")}. Say hi!` : "You have a lot in common. Say hi!"; // nobody wrote yet
  return message.sent_by_me ? `You: ${message.text}` : message.text;
}

function shortTime(isoTime: string): string {
  const sent = new Date(isoTime);
  const isToday = sent.toDateString() === new Date().toDateString();
  return isToday ? sent.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }) : sent.toLocaleDateString([], { month: "short", day: "numeric" });
}

export function ChatsList({ connections, onOpen, onDiscover }: Props) {
  if (connections.length === 0) {
    return <EmptyState icon="chatbubbles-outline" title="No connections yet" actionTitle="Go to Discover" onAction={onDiscover}
      message="When you and someone nearby both say yes, your chat appears here." />;
  }
  const newestFirst = [...connections].sort((first, second) => // by last message, else by when we connected
    (second.last_message?.id ?? 0) - (first.last_message?.id ?? 0) || second.id - first.id);
  return (
    <View>
      {newestFirst.map((connection) => (
        <ListRow key={connection.id} name={connection.other_first_name} subtitle={preview(connection)}
          subtitleIsBold={connection.unread_count > 0} onPress={() => onOpen(connection)}
          right={
            <View style={styles.right}>
              {connection.last_message && <Text style={styles.time}>{shortTime(connection.last_message.created_at)}</Text>}
              {connection.unread_count > 0 && <View style={styles.badge}><Text style={styles.badgeText}>{connection.unread_count}</Text></View>}
            </View>
          } />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  right: { alignItems: "flex-end", gap: spacing.xs },
  time: { ...typography.small, color: colors.textFaint },
  badge: { minWidth: 22, height: 22, borderRadius: 11, backgroundColor: colors.brand, alignItems: "center", justifyContent: "center", paddingHorizontal: 6 },
  badgeText: { color: colors.white, fontSize: 12, fontWeight: "700" },
});
