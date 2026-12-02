// Decides what the app shows: splash, the sign up and login flow, interest onboarding, or the main app.

import { createNativeStackNavigator } from "@react-navigation/native-stack"; // screens that slide in

import { BuzzSheet } from "../components/BuzzSheet"; // the yes / no popup, above every screen
import { RevealSheet } from "../components/RevealSheet"; // "You matched with Sam!"
import { TravelToast } from "../components/TravelToast"; // "Sam is in Chicago too!"
import { useAuth } from "../context/AuthContext"; // who is logged in
import { LocationProvider } from "../context/LocationContext"; // discovery loop
import { TravelProvider } from "../context/TravelContext"; // travel mode
import { UpdatesProvider } from "../context/UpdatesContext"; // the 5 second check
import { InterestPickerScreen } from "../screens/onboarding/InterestPickerScreen";
import { LoginScreen } from "../screens/onboarding/LoginScreen";
import { SignupScreen } from "../screens/onboarding/SignupScreen";
import { SplashScreen } from "../screens/onboarding/SplashScreen";
import { WelcomeScreen } from "../screens/onboarding/WelcomeScreen";
import { ChatScreen } from "../screens/people/ChatScreen";
import { ReportScreen } from "../screens/people/ReportScreen";
import { AboutYouScreen } from "../screens/profile/AboutYouScreen";
import { BlockedPeopleScreen } from "../screens/profile/BlockedPeopleScreen";
import { MatchingPreferencesScreen } from "../screens/profile/MatchingPreferencesScreen";
import { DeleteAccountScreen } from "../screens/profile/DeleteAccountScreen";
import { MainTabs } from "./MainTabs"; // the five tabs
import { AuthStackParams, MainStackParams } from "./navigation_types"; // screen names

const AuthStack = createNativeStackNavigator<AuthStackParams>();
const MainStack = createNativeStackNavigator<MainStackParams>();

export function RootNavigator() {
  const { status, profile } = useAuth();
  if (status === "loading") return <SplashScreen />;
  if (status === "signedOut") {
    return (
      <AuthStack.Navigator screenOptions={{ headerShown: false }}>
        <AuthStack.Screen name="Welcome" component={WelcomeScreen} />
        <AuthStack.Screen name="Signup" component={SignupScreen} />
        <AuthStack.Screen name="Login" component={LoginScreen} />
      </AuthStack.Navigator>
    );
  }
  if (!profile?.interest_tags.length) return <InterestPickerScreen isOnboarding />; // first pick interests
  return (
    <LocationProvider>
      <UpdatesProvider>
        <TravelProvider>
          <MainStack.Navigator screenOptions={{ headerShown: false }}>
            <MainStack.Screen name="Tabs" component={MainTabs} />
            <MainStack.Screen name="Chat" component={ChatScreen} />
            <MainStack.Screen name="EditInterests" component={InterestPickerScreen} options={{ presentation: "modal" }} />
            <MainStack.Screen name="DeleteAccount" component={DeleteAccountScreen} options={{ presentation: "modal" }} />
            <MainStack.Screen name="Report" component={ReportScreen} options={{ presentation: "modal" }} />
            <MainStack.Screen name="BlockedPeople" component={BlockedPeopleScreen} options={{ presentation: "modal" }} />
            <MainStack.Screen name="MatchingPreferences" component={MatchingPreferencesScreen} options={{ presentation: "modal" }} />
            <MainStack.Screen name="AboutYou" component={AboutYouScreen} options={{ presentation: "modal" }} />
          </MainStack.Navigator>
          <BuzzSheet />
          <RevealSheet />
          <TravelToast />
        </TravelProvider>
      </UpdatesProvider>
    </LocationProvider>
  );
}
