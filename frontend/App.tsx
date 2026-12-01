// The root of the phone app. It only decides which screen to show, using one state variable.
// v2: a navigation library once there are more screens.

import { useState } from "react"; // React tool for storing values

import { deleteLoginToken, saveLoginToken } from "./src/saved_login/login_token_storage"; // saved login
import { ChatScreen } from "./src/screens/ChatScreen";
import { ConnectedListScreen } from "./src/screens/ConnectedListScreen";
import { InterestPickerScreen } from "./src/screens/InterestPickerScreen";
import { LoginScreen } from "./src/screens/LoginScreen";
import { NearbyScreen } from "./src/screens/NearbyScreen";
import { SignupScreen } from "./src/screens/SignupScreen";
import { StartingScreen } from "./src/screens/StartingScreen";
import { ConnectedMatch } from "./src/server_calls/match_calls"; // the person a chat is with

type ScreenName = "starting" | "signup" | "login" | "interests" | "nearby" | "connected" | "chat"; // every screen

export default function App() {
  const [currentScreen, setCurrentScreen] = useState<ScreenName>("starting"); // always begin by checking login
  const [loginToken, setLoginToken] = useState<string>(""); // empty until logged in
  const [chatPartner, setChatPartner] = useState<ConnectedMatch | null>(null); // who the open chat is with

  async function rememberLogin(newToken: string): Promise<void> {
    await saveLoginToken(newToken); // survives closing the app
    setCurrentScreen("starting"); // StartingScreen then decides: tag picker or Nearby
  }

  async function logOut(): Promise<void> {
    await deleteLoginToken(); // v2: also delete the token on the server
    setLoginToken("");
    setCurrentScreen("login");
  }

  function openChat(connection: ConnectedMatch): void {
    setChatPartner(connection);
    setCurrentScreen("chat");
  }

  if (currentScreen === "starting") {
    return <StartingScreen
      onLoggedIn={(savedToken, hasPickedTags) => { setLoginToken(savedToken); setCurrentScreen(hasPickedTags ? "nearby" : "interests"); }}
      onNeedsLogin={() => setCurrentScreen("signup")} />;
  }
  if (currentScreen === "signup") return <SignupScreen onSignedUp={rememberLogin} onWantsLogin={() => setCurrentScreen("login")} />;
  if (currentScreen === "login") return <LoginScreen onLoggedIn={rememberLogin} onWantsSignup={() => setCurrentScreen("signup")} />;
  if (currentScreen === "interests") {
    return <InterestPickerScreen loginToken={loginToken} onSaved={() => setCurrentScreen("nearby")} />;
  }
  if (currentScreen === "connected") {
    return <ConnectedListScreen loginToken={loginToken} onOpenChat={openChat} onBack={() => setCurrentScreen("nearby")} />;
  }
  if (currentScreen === "chat" && chatPartner) {
    return <ChatScreen loginToken={loginToken} matchId={chatPartner.id} otherFirstName={chatPartner.other_first_name}
      onBack={() => setCurrentScreen("connected")} />;
  }
  return <NearbyScreen loginToken={loginToken} onEditInterests={() => setCurrentScreen("interests")}
    onShowConnections={() => setCurrentScreen("connected")} onOpenChat={openChat} onLogOut={logOut} />;
}
