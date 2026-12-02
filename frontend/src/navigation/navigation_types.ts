// The names of every screen and what each one needs, so navigation is checked by TypeScript.

import { NativeStackNavigationProp } from "@react-navigation/native-stack"; // type of the navigation object

export type AuthStackParams = { Welcome: undefined; Signup: undefined; Login: undefined }; // before login

export type MainStackParams = {
  Tabs: undefined; // the five tabs
  Chat: { connectionId: number; firstName: string }; // opens on top of the tabs
  EditInterests: undefined;
  DeleteAccount: undefined; // asks for email and password again
  Report: { connectionId: number; firstName: string }; // report and block
  BlockedPeople: undefined; // unblock
  MatchingPreferences: undefined; // distance and quiet hours
  AboutYou: undefined; // questions answered in your own words
};

export type TabParams = { Discover: undefined; Events: undefined; Travel: undefined; People: undefined; Profile: undefined };

export type MainNavigation = NativeStackNavigationProp<MainStackParams>; // used with useNavigation()
