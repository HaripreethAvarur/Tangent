// The bottom tab bar: Discover, Events, Travel, People, Profile, with badges for unread messages and requests.

import { Ionicons } from "@expo/vector-icons"; // tab icons
import { createBottomTabNavigator } from "@react-navigation/bottom-tabs"; // the tab bar

import { StyleSheet, View } from "react-native"; // building blocks

import { useReduceMotion } from "../components/useReduceMotion"; // respect "reduce motion"
import { useUpdates } from "../context/UpdatesContext"; // badge counts
import { t } from "../i18n/t"; // translations
import { DiscoverScreen } from "../screens/discover/DiscoverScreen";
import { EventsScreen } from "../screens/events/EventsScreen";
import { PeopleScreen } from "../screens/people/PeopleScreen";
import { ProfileScreen } from "../screens/profile/ProfileScreen";
import { TravelScreen } from "../screens/travel/TravelScreen";
import { colors, radius } from "../theme/theme"; // design system
import { TabParams } from "./navigation_types"; // screen names

const Tabs = createBottomTabNavigator<TabParams>();

const TAB_ICONS: Record<keyof TabParams, React.ComponentProps<typeof Ionicons>["name"]> = {
  Discover: "radio-outline", Events: "ticket-outline", Travel: "airplane-outline", People: "chatbubbles-outline", Profile: "person-circle-outline",
};

const styles = StyleSheet.create({
  bar: { // the bar itself
    borderTopColor: colors.border, backgroundColor: colors.surface, paddingTop: 3 },
  label: { fontWeight: "600", fontSize: 11 },
  badge: { backgroundColor: colors.brandDeep, color: colors.white },
  icon: { width: 40, /* a pill behind each icon */ height: 26, borderRadius: radius.pill, alignItems: "center", justifyContent: "center" },
  selected: { backgroundColor: colors.brandSoft }, // filled for the current tab
});

export function MainTabs() {
  const reduceMotion = useReduceMotion();
  const { updates } = useUpdates();
  const peopleBadge = (updates?.unread_message_count ?? 0) + (updates?.incoming_friend_request_count ?? 0); // chats plus requests
  return (
    <Tabs.Navigator screenOptions={({ route }) => ({
      headerShown: false, // each screen draws its own big title
      tabBarActiveTintColor: colors.brand,
      tabBarInactiveTintColor: colors.textFaint,
      animation: reduceMotion ? "none" : "fade", // soft fade between tabs
      tabBarStyle: styles.bar,
      tabBarLabelStyle: styles.label,
      tabBarBadgeStyle: styles.badge,
      tabBarIcon: ({ color, focused }) => (
        <View style={[styles.icon, focused && styles.selected]}>
          <Ionicons name={TAB_ICONS[route.name]} size={20} color={color} />
        </View>
      ),
    })}>
      <Tabs.Screen name="Discover" component={DiscoverScreen} options={{ title: t("tabs.discover") }} />
      <Tabs.Screen name="Events" component={EventsScreen} options={{ title: t("tabs.events"), tabBarBadge: updates?.event_name ? "on" : undefined }} />
      <Tabs.Screen name="Travel" component={TravelScreen} options={{ title: t("tabs.travel") }} />
      <Tabs.Screen name="People" component={PeopleScreen} options={{ title: t("tabs.people"), tabBarBadge: peopleBadge || undefined }} />
      <Tabs.Screen name="Profile" component={ProfileScreen} options={{ title: t("tabs.profile") }} />
    </Tabs.Navigator>
  );
}
