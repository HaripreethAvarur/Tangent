// Shown when the app opens: checks for a saved login and decides where to go next.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { ActivityIndicator, Button, Text, View } from "react-native"; // spinner, button, text, layout

import { deleteLoginToken, readLoginToken } from "../saved_login/login_token_storage"; // saved token
import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { getProfile } from "../server_calls/profile_calls"; // GET /profile
import { screenStyles } from "./screen_styles"; // shared look

type Props = {
  onLoggedIn: (loginToken: string, hasPickedTags: boolean) => void; // saved login still works
  onNeedsLogin: () => void; // nobody is logged in on this phone
};

export function StartingScreen({ onLoggedIn, onNeedsLogin }: Props) {
  const [problem, setProblem] = useState<string | null>(null); // shown with a retry button
  const [attemptNumber, setAttemptNumber] = useState<number>(0); // changing it re-runs the check

  useEffect(() => {
    async function checkSavedLogin(): Promise<void> {
      const savedToken = await readLoginToken(); // null when nobody logged in before
      if (!savedToken) return onNeedsLogin();
      try {
        const profile = await getProfile(savedToken); // also proves the token still works
        onLoggedIn(savedToken, profile.interest_tags.length > 0);
      } catch (error) {
        const serverProblem = error as ServerProblem;
        if (serverProblem.status === 401) { // the server no longer knows this token
          await deleteLoginToken();
          return onNeedsLogin();
        }
        setProblem(serverProblem.message); // for example no internet; keep the token and let them retry
      }
    }
    checkSavedLogin();
  }, [attemptNumber]);

  return (
    <View style={screenStyles.screen}>
      <Text style={screenStyles.title}>Tangent</Text>
      {problem ? <Text style={screenStyles.problem}>{problem}</Text> : <ActivityIndicator size="large" />}
      {!problem && <Text style={screenStyles.centeredText}>Connecting (can take a minute if the server was asleep)</Text>}
      {problem && <Button title="Try again" onPress={() => { setProblem(null); setAttemptNumber(attemptNumber + 1); }} />}
    </View>
  );
}
