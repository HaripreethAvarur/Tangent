// Account actions on the Profile tab: download my data, see the source code, delete my account.

import { NavigationProp, ParamListBase, useNavigation } from "@react-navigation/native"; // open the delete screen
import { Alert, Linking, Share, StyleSheet } from "react-native"; // building blocks

import { Card } from "../../components/ui/Card"; // the panel
import { ListRow } from "../../components/ui/ListRow"; // one action per row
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
      <ListRow name="About you" subtitle="Answer in your own words for better matches" onPress={() => navigation.navigate("AboutYou")} />
      <ListRow name="Matching preferences" subtitle="Discovery distance and quiet hours" onPress={() => navigation.navigate("MatchingPreferences")} />
      <ListRow name="Download my data" subtitle="Everything the server keeps about you, as a file" onPress={downloadMyData} />
      <ListRow name="Blocked people" subtitle="See and unblock the people you blocked" onPress={() => navigation.navigate("BlockedPeople")} />
      <ListRow name="Source code" subtitle="Tangent is open source (AGPL-3.0). See exactly what it does." onPress={openSourceCode} />
      <ListRow name="Delete my account" subtitle="Removes your account, matches, chats and friends" onPress={() => navigation.navigate("DeleteAccount")} />
    </Card>
  );
}

const styles = StyleSheet.create({ card: { paddingVertical: spacing.xs } });
