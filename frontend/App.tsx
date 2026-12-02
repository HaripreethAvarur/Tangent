// The root of the phone app: safe-area handling, the logged-in state, and navigation.

import { DefaultTheme, NavigationContainer } from "@react-navigation/native"; // keeps track of screens
import { StatusBar } from "expo-status-bar"; // dark status bar text on our light screens
import { KeyboardProvider } from "react-native-keyboard-controller"; // lets screens follow the keyboard frame by frame
import { SafeAreaProvider } from "react-native-safe-area-context"; // knows where the notch and home bar are

import { AuthProvider } from "./src/context/AuthContext"; // who is logged in
import { navigationRef } from "./src/navigation/navigation_ref"; // lets the reveal sheet open a chat
import { RootNavigator } from "./src/navigation/RootNavigator"; // which screens to show
import { colors } from "./src/theme/theme"; // design system

const navigationTheme = { ...DefaultTheme, colors: { ...DefaultTheme.colors, background: colors.background, primary: colors.brand } };

export default function App() {
  return (
    <SafeAreaProvider>
      <KeyboardProvider>
      <AuthProvider>
        <NavigationContainer theme={navigationTheme} ref={navigationRef}>
          <StatusBar style="dark" />
          <RootNavigator />
        </NavigationContainer>
      </AuthProvider>
      </KeyboardProvider>
    </SafeAreaProvider>
  );
}
