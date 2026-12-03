// Account actions on the Profile tab: download my data, see the source code, delete my account.

import { NavigationProp, ParamListBase, useNavigation } from "@react-navigation/native"; // open the delete screen
import { Alert, Linking, Share, StyleSheet } from "react-native"; // building blocks

import { Card } from "../../components/ui/Card"; // the panel
import { SettingsRow } from "../../components/ui/SettingsRow"; // one action per row, with an icon
import { useAuth } from "../../context/AuthContext"; // the token
import { exportMyData, getSourceCode } from "../../server_calls/account_calls"; // export and source
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { spacing } from "../../theme/theme"; // design system

export function ProfileActionsCard() {
  const { loginToken } = useAuth();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();

  async function downloadMyData(): Promise<void> {
    try {
      const everything = await exportMyData(loginToken);
      await Share.share({ title: "My Tangent data", message: JSON.stringify(everything, null, 2) }); // save or send it anywhere
    } catch (error) { Alert.alert("Could not download your data", problemMessage(error)); }
  }

  async function openSourceCode(): Promise<void> {
    const about = await getSourceCode().catch(() => null); // the server says where its own code lives
    if (about) Linking.openURL(about.source_code_url);
  }

  return (
    <Card style={styles.card}>
      <SettingsRow icon="chatbubble-ellipses-outline" title="About you" subtitle="Answer in your own words for better matches" onPress={() => navigation.navigate("AboutYou")} />
      <SettingsRow icon="options-outline" title="Matching preferences" subtitle="Discovery distance and quiet hours" onPress={() => navigation.navigate("MatchingPreferences")} />
      <SettingsRow icon="download-outline" title="Download my data" subtitle="Everything the server keeps about you, as a file" onPress={downloadMyData} />
      <SettingsRow icon="ban-outline" title="Blocked people" subtitle="See and unblock the people you blocked" onPress={() => navigation.navigate("BlockedPeople")} />
      <SettingsRow icon="code-slash-outline" title="Source code" subtitle="Tangent is open source (AGPL-3.0). See exactly what it does." onPress={openSourceCode} />
      <SettingsRow icon="trash-outline" title="Delete my account" isDanger subtitle="Removes your account, matches, chats and friends" onPress={() => navigation.navigate("DeleteAccount")} />
    </Card>
  );
}

const styles = StyleSheet.create({ card: { paddingVertical: spacing.xs } });
