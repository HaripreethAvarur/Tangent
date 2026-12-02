// Two or three side-by-side choices, like "Chats | Friends", with an optional count on each.

import * as Haptics from "expo-haptics"; // selection click
import { Pressable, StyleSheet, Text, View } from "react-native"; // building blocks

import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

type Segment = { key: string; label: string; count?: number };

type Props = { segments: Segment[]; selectedKey: string; onSelect: (key: string) => void };

export function SegmentedControl({ segments, selectedKey, onSelect }: Props) {
  return (
    <View style={styles.track}>
      {segments.map((segment) => {
        const isSelected = segment.key === selectedKey;
        return (
          <Pressable key={segment.key} style={[styles.segment, isSelected && styles.selected]} accessibilityRole="tab"
            accessibilityState={{ selected: isSelected }} accessibilityLabel={segment.count ? `${segment.label}, ${segment.count} new` : segment.label}
            onPress={() => { Haptics.selectionAsync(); onSelect(segment.key); }}>
            <Text style={[styles.label, isSelected && styles.selectedLabel]}>{segment.label}</Text>
            {!!segment.count && <View style={styles.count}><Text style={styles.countText}>{segment.count}</Text></View>}
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  track: { flexDirection: "row", backgroundColor: colors.border, borderRadius: radius.md, padding: 3 },
  segment: { flex: 1, flexDirection: "row", gap: spacing.xs, alignItems: "center", justifyContent: "center", paddingVertical: spacing.sm, borderRadius: radius.sm },
  selected: { backgroundColor: colors.surface },
  label: { ...typography.bodyStrong, color: colors.textMuted },
  selectedLabel: { color: colors.text },
  count: { minWidth: 20, height: 20, borderRadius: 10, backgroundColor: colors.accent, alignItems: "center", justifyContent: "center", paddingHorizontal: 5 },
  countText: { color: colors.white, fontSize: 11, fontWeight: "700" },
});
