// The "..." button in a chat header: report or block the other person.

import { Ionicons } from "@expo/vector-icons"; // menu icon
import { NavigationProp, ParamListBase, useNavigation } from "@react-navigation/native"; // leave the chat, open the report form
import { Alert, Pressable } from "react-native"; // menu and button

import { useAuth } from "../../context/AuthContext"; // token
import { useUpdates } from "../../context/UpdatesContext"; // refresh lists and badges
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { blockConnection } from "../../server_calls/safety_calls"; // POST /safety/block
import { colors } from "../../theme/theme"; // design system

type Props = { connectionId: number; firstName: string };

export function ChatSafetyMenu({ connectionId, firstName }: Props) {
  const { loginToken } = useAuth();
  const { checkNow } = useUpdates();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();

  function confirmBlock(): void {
    Alert.alert(`Block ${firstName}?`, "You will not see each other's chat again, you will not be matched again, and any friendship ends. They are not told.", [
      { text: "Cancel", style: "cancel" },
      { text: "Block", style: "destructive", onPress: () => blockConnection(loginToken, connectionId)
        .then(() => { checkNow(); navigation.goBack(); }).catch((error) => Alert.alert("Could not block", problemMessage(error))) },
    ]);
  }

  function openMenu(): void {
    Alert.alert(firstName, undefined, [
      { text: `Report ${firstName}`, onPress: () => navigation.navigate("Report", { connectionId, firstName }) },
      { text: `Block ${firstName}`, style: "destructive", onPress: confirmBlock },
      { text: "Cancel", style: "cancel" },
    ]);
  }

  return (
    <Pressable onPress={openMenu} hitSlop={12} accessibilityRole="button" accessibilityLabel={`Report or block ${firstName}`}>
      <Ionicons name="ellipsis-horizontal-circle-outline" size={26} color={colors.textMuted} />
    </Pressable>
  );
}
