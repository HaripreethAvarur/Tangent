// A labelled text box with an optional icon, and an eye button for passwords.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo
import { useState } from "react"; // React tool for storing values
import { Pressable, StyleSheet, Text, TextInput, TextInputProps, View } from "react-native";

import { colors, radius, spacing, typography } from "../../theme/theme"; // design system

type IconName = React.ComponentProps<typeof Ionicons>["name"];

type Props = TextInputProps & { label: string; icon?: IconName; isPassword?: boolean };

export function TextField({ label, icon, isPassword, style, ...inputProps }: Props) {
  const [isHidden, setIsHidden] = useState<boolean>(true); // passwords start hidden
  const [isFocused, setIsFocused] = useState<boolean>(false); // highlights the box while typing
  return (
    <View style={styles.wrapper}>
      <Text style={styles.label}>{label}</Text>
      <View style={[styles.box, isFocused && styles.focused]}>
        {icon && <Ionicons name={icon} size={20} color={isFocused ? colors.brand : colors.textFaint} />}
        <TextInput
          {...inputProps}
          style={[styles.input, style]}
          placeholderTextColor={colors.textFaint}
          secureTextEntry={isPassword && isHidden}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
        />
        {isPassword && ( // show or hide the password
          <Pressable onPress={() => setIsHidden(!isHidden)} hitSlop={12}>
            <Ionicons name={isHidden ? "eye-outline" : "eye-off-outline"} size={20} color={colors.textMuted} />
          </Pressable>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { marginBottom: spacing.lg },
  label: { ...typography.small, color: colors.textMuted, marginBottom: spacing.xs },
  box: {
    flexDirection: "row", alignItems: "center", gap: spacing.sm, minHeight: 52, paddingHorizontal: spacing.md,
    borderRadius: radius.md, borderWidth: 1.5, borderColor: colors.border, backgroundColor: colors.surface,
  },
  focused: { borderColor: colors.brand },
  input: { flex: 1, ...typography.body, color: colors.text, paddingVertical: spacing.md },
});
