// A card of short, plain-language promises, each with a green icon. Used for privacy explanations.

import { Ionicons } from "@expo/vector-icons"; // icons
import { StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, spacing, typography } from "../../theme/theme"; // design system
import { Card } from "./Card"; // the panel

type IconName = React.ComponentProps<typeof Ionicons>["name"];

type Props = { title?: string; promises: { icon: IconName; text: string }[] };

export function PromiseCard({ title, promises }: Props) {
  return (
    <Card style={styles.card}>
      {title && <Text style={styles.title}>{title}</Text>}
      {promises.map((promise) => (
        <View key={promise.text} style={styles.row}>
          <Ionicons name={promise.icon} size={18} color={colors.success} />
          <Text style={styles.text}>{promise.text}</Text>
        </View>
      ))}
    </Card>
  );
}

const styles = StyleSheet.create({
  card: { gap: spacing.md },
  title: { ...typography.bodyStrong, color: colors.text },
  row: { flexDirection: "row", gap: spacing.sm },
  text: { ...typography.small, color: colors.textMuted, flex: 1 },
});
