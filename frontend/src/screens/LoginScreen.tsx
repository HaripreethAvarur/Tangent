// Log in to an existing account with email and password.

import { useState } from "react"; // React tool for storing values
import { Button, KeyboardAvoidingView, Text, TextInput } from "react-native"; // screen building blocks

import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { logIn } from "../server_calls/login_calls"; // POST /login
import { screenStyles } from "./screen_styles"; // shared look

type Props = {
  onLoggedIn: (loginToken: string) => void; // password was right, here is the token
  onWantsSignup: () => void; // switch to the signup screen instead
};

export function LoginScreen({ onLoggedIn, onWantsSignup }: Props) {
  const [email, setEmail] = useState<string>(""); // what is typed in each box
  const [password, setPassword] = useState<string>("");
  const [problem, setProblem] = useState<string | null>(null); // error from the server, if any
  const [isSending, setIsSending] = useState<boolean>(false); // stops double taps

  async function submitLogin(): Promise<void> {
    setIsSending(true);
    setProblem(null);
    try {
      onLoggedIn(await logIn(email, password)); // hand the token to App
    } catch (error) {
      setProblem((error as ServerProblem).message); // for example "Wrong email or password"
      setIsSending(false);
    }
  }

  return (
    <KeyboardAvoidingView behavior="padding" style={screenStyles.screen}>
      <Text style={screenStyles.title}>Welcome back</Text>
      <TextInput style={screenStyles.input} placeholder="Email" value={email} onChangeText={setEmail}
        autoCapitalize="none" keyboardType="email-address" autoCorrect={false} />
      <TextInput style={screenStyles.input} placeholder="Password" value={password}
        onChangeText={setPassword} secureTextEntry autoCapitalize="none" />
      {problem && <Text style={screenStyles.problem}>{problem}</Text>}
      <Button title={isSending ? "Logging in..." : "Log in"} onPress={submitLogin} disabled={isSending} />
      <Button title="Create a new account" onPress={onWantsSignup} />
    </KeyboardAvoidingView>
  );
}
