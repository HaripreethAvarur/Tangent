// The main screen once logged in: "Looking for people near you". Sends GPS every 15 seconds, checks for
// matches and connections every 5 seconds, and shows the buzz and reveal popups.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { Button, Text, View } from "react-native"; // screen building blocks

import { BuzzPrompt } from "../components/BuzzPrompt"; // the Yes / No popup
import { RevealPrompt } from "../components/RevealPrompt"; // "You matched with Sam!"
import { useCheckForConnectionsEvery5Seconds } from "../repeating_tasks/useCheckForConnectionsEvery5Seconds";
import { useCheckForMatchesEvery5Seconds } from "../repeating_tasks/useCheckForMatchesEvery5Seconds";
import { useSendLocationEvery15Seconds } from "../repeating_tasks/useSendLocationEvery15Seconds";
import { ConnectedMatch } from "../server_calls/match_calls"; // someone I connected with
import { getProfile, Profile } from "../server_calls/profile_calls"; // GET /profile
import { screenStyles } from "./screen_styles"; // shared look

type Props = {
  loginToken: string; // proves who we are to the server
  onEditInterests: () => void; // go to the tag picker
  onShowConnections: () => void; // go to the list of people I connected with
  onOpenChat: (connection: ConnectedMatch) => void; // go straight to the chat with someone
  onLogOut: () => void; // forget the login on this phone
};

export function NearbyScreen({ loginToken, onEditInterests, onShowConnections, onOpenChat, onLogOut }: Props) {
  const [profile, setProfile] = useState<Profile | null>(null); // for the greeting and tag list
  const locationStatus = useSendLocationEvery15Seconds(loginToken); // 15 second GPS loop
  const { currentBuzz, closeBuzz } = useCheckForMatchesEvery5Seconds(loginToken); // 5 second match loop
  const { newConnection, closeNewConnection } = useCheckForConnectionsEvery5Seconds(loginToken); // reveal loop

  useEffect(() => {
    getProfile(loginToken).then(setProfile).catch(() => setProfile(null)); // greeting is optional
  }, [loginToken]);

  useEffect(() => {
    if (newConnection) closeBuzz(); // iOS shows one popup at a time, so the reveal replaces the buzz
  }, [newConnection]);

  return (
    <View style={screenStyles.screen}>
      <Text style={screenStyles.title}>Hi {profile?.first_name ?? "there"}</Text>
      <Text style={screenStyles.centeredText}>Looking for people near you...</Text>
      <Text style={screenStyles.centeredText}>Your interests: {profile?.interest_tags.join(", ") ?? "loading"}</Text>
      <View style={screenStyles.gap} />
      {/* Developer details, useful while testing. v2: hide behind a developer mode switch. */}
      <Text style={screenStyles.centeredText}>Latitude: {locationStatus.latitude?.toFixed(5) ?? "waiting for GPS"}</Text>
      <Text style={screenStyles.centeredText}>Longitude: {locationStatus.longitude?.toFixed(5) ?? "waiting for GPS"}</Text>
      <Text style={screenStyles.centeredText}>Last sent: {locationStatus.lastSuccessfulSendTime ?? "not yet"}</Text>
      {locationStatus.problem && <Text style={screenStyles.problem}>{locationStatus.problem}</Text>}
      <View style={screenStyles.gap} />
      <Button title="My connections" onPress={onShowConnections} />
      <Button title="Edit interests" onPress={onEditInterests} />
      <Button title="Log out" onPress={onLogOut} />
      {/* key gives every match a fresh popup, so text from an earlier buzz never carries over */}
      <BuzzPrompt key={currentBuzz?.id ?? "none"} match={currentBuzz} loginToken={loginToken} onClose={closeBuzz} />
      <RevealPrompt connection={newConnection} onClose={closeNewConnection}
        onSayHi={() => { closeNewConnection(); if (newConnection) onOpenChat(newConnection); }}
        onSeeConnections={() => { closeNewConnection(); onShowConnections(); }} />
    </View>
  );
}
