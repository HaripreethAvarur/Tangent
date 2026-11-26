// Create an account with email, password and first name.

import { useState } from "react"; // React tool for storing values
import { Button, KeyboardAvoidingView, Text, TextInput } from "react-native"; // screen building blocks

import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { signUp } from "../server_calls/login_calls"; // POST /signup
import { screenStyles } from "./screen_styles"; // shared look

type Props = {
  onSignedUp: (loginToken: string) => void; // account made, here is the token
  onWantsLogin: () => void; // switch to the login screen instead
};

export function SignupScreen({ onSignedUp, onWantsLogin }: Props) {
  const [email, setEmail] = useState<string>(""); // what is typed in each box
  const [password, setPassword] = useState<string>("");
  const [firstName, setFirstName] = useState<string>("");
  const [problem, setProblem] = useState<string | null>(null); // error from the server, if any
  const [isSending, setIsSending] = useState<boolean>(false); // stops double taps

  async function submitSignup(): Promise<void> {
    setIsSending(true);
    setProblem(null);
    try {
      onSignedUp(await signUp(email, password, firstName)); // hand the token to App
    } catch (error) {
      setProblem((error as ServerProblem).message); // for example "An account with this email already exists"
      setIsSending(false);
    }
  }

  return (
    <KeyboardAvoidingView behavior="padding" style={screenStyles.screen}>
      <Text style={screenStyles.title}>Join Tangent</Text>
      <TextInput style={screenStyles.input} placeholder="First name" value={firstName} onChangeText={setFirstName} />
      <TextInput style={screenStyles.input} placeholder="Email" value={email} onChangeText={setEmail}
        autoCapitalize="none" keyboardType="email-address" autoCorrect={false} />
      <TextInput style={screenStyles.input} placeholder="Password (at least 8 characters)" value={password}
        onChangeText={setPassword} secureTextEntry autoCapitalize="none" />
      {problem && <Text style={screenStyles.problem}>{problem}</Text>}
      <Button title={isSending ? "Signing up..." : "Sign up"} onPress={submitSignup} disabled={isSending} />
      <Button title="I already have an account" onPress={onWantsLogin} />
    </KeyboardAvoidingView>
  );
}
