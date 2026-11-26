// The main screen once logged in: "Looking for people near you", while GPS is sent every 15 seconds.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { Button, Text, View } from "react-native"; // screen building blocks

import { useSendLocationEvery15Seconds } from "../repeating_tasks/useSendLocationEvery15Seconds"; // GPS loop
import { getProfile, Profile } from "../server_calls/profile_calls"; // GET /profile
import { screenStyles } from "./screen_styles"; // shared look

type Props = {
  loginToken: string; // proves who we are to the server
  onEditInterests: () => void; // go back to the tag picker
  onLogOut: () => void; // forget the login on this phone
};

export function NearbyScreen({ loginToken, onEditInterests, onLogOut }: Props) {
  const [profile, setProfile] = useState<Profile | null>(null); // for the greeting and tag list
  const locationStatus = useSendLocationEvery15Seconds(loginToken); // starts the 15 second loop

  useEffect(() => {
    getProfile(loginToken).then(setProfile).catch(() => setProfile(null)); // greeting is optional
  }, [loginToken]);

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
      <Button title="Edit interests" onPress={onEditInterests} />
      <Button title="Log out" onPress={onLogOut} />
    </View>
  );
}
