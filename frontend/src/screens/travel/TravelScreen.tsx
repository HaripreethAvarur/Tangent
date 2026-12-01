// The Travel tab: two opt-in switches, the city I am in, and which friends are here too.

import { NavigationProp, ParamListBase, useNavigation } from "@react-navigation/native"; // open a chat
import { StyleSheet, Text } from "react-native"; // building blocks

import { Banner } from "../../components/ui/Banner"; // problems
import { Button } from "../../components/ui/Button"; // message, allow location
import { Card } from "../../components/ui/Card"; // panels
import { EmptyState } from "../../components/ui/EmptyState"; // nobody here yet
import { ListRow } from "../../components/ui/ListRow"; // one friend
import { Screen } from "../../components/ui/Screen"; // frame
import { ToggleRow } from "../../components/ui/ToggleRow"; // the two switches
import { useLocationSharing } from "../../context/LocationContext"; // permission
import { useTravel } from "../../context/TravelContext"; // travel state
import { colors, spacing, typography } from "../../theme/theme"; // design system
import { TravelHero } from "./TravelHero"; // city and friend count
import { TravelPrivacyCard } from "./TravelPrivacyCard"; // what is shared

export function TravelScreen() {
  const { settings, friendsHere, problem, changeSettings } = useTravel();
  const { permission, askPermission } = useLocationSharing();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const city = friendsHere?.city_label;
  const friends = friendsHere?.friends ?? [];
  return (
    <Screen title="Travel" subtitle="Find friends in the city you are visiting">
      <TravelHero isTravelling={settings.travelling} cityLabel={city} friendCount={friends.length} />
      <Card>
        <ToggleRow icon="airplane-outline" title="I'm travelling" description="Show me friends who are in the city I'm in"
          value={settings.travelling} onChange={(travelling) => changeSettings({ ...settings, travelling })} />
        <ToggleRow icon="home-outline" title="Let visiting friends see I'm here" description="Friends travelling to my city can see I'm around"
          value={settings.visible_to_visiting_friends} onChange={(visible) => changeSettings({ ...settings, visible_to_visiting_friends: visible })} />
      </Card>
      {permission !== "granted" && (settings.travelling || settings.visible_to_visiting_friends) && (
        <Banner kind="warning" message="Your phone needs location to work out which city you are in." actionTitle="Allow" onAction={askPermission} />
      )}
      {problem && <Banner kind="error" message={problem} />}
      {settings.travelling && (
        <Card>
          <Text style={styles.sectionTitle}>Friends in {city ?? "this city"}</Text>
          {friends.length === 0 ? (
            <EmptyState icon="people-outline" title="No friends here yet" message="When a friend who chose to be visible is in this city, they will show up here." />
          ) : friends.map((friend) => (
            <ListRow key={friend.friendship_id} name={friend.first_name} subtitle={`In ${city}`}
              right={<Button title="Message" icon="chatbubble-outline" variant="secondary" compact
                onPress={() => navigation.navigate("Chat", { connectionId: friend.connection_id, firstName: friend.first_name })} />} />
          ))}
        </Card>
      )}
      <TravelPrivacyCard />
    </Screen>
  );
}

const styles = StyleSheet.create({
  sectionTitle: { ...typography.heading, color: colors.text, marginBottom: spacing.xs },
});
