// Log in with email and password.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useState } from "react"; // React tool for storing values

import { Banner } from "../../components/ui/Banner"; // error message
import { Button } from "../../components/ui/Button"; // main action
import { TextField } from "../../components/ui/TextField"; // inputs
import { useAuth } from "../../context/AuthContext"; // signIn
import { AuthStackParams } from "../../navigation/navigation_types"; // screen names
import { logIn } from "../../server_calls/login_calls"; // POST /login
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { AuthFormLayout } from "./AuthFormLayout"; // shared frame

export function LoginScreen({ navigation }: NativeStackScreenProps<AuthStackParams, "Login">) {
  const { signIn } = useAuth();
  const [email, setEmail] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [problem, setProblem] = useState<string | null>(null);
  const [isSending, setIsSending] = useState<boolean>(false);

  async function submit(): Promise<void> {
    setIsSending(true);
    setProblem(null);
    try {
      await signIn(await logIn(email.trim(), password)); // the app moves on by itself
    } catch (error) {
      setProblem(problemMessage(error)); // for example "Wrong email or password"
      setIsSending(false);
    }
  }

  return (
    <AuthFormLayout title="Welcome back" subtitle="Log in to see who is around."
      onBack={() => navigation.goBack()} footerText="New to Tangent?" footerAction="Create an account" onFooterPress={() => navigation.replace("Signup")}>
      <TextField label="Email" icon="mail-outline" value={email} onChangeText={setEmail} placeholder="you@umich.edu"
        autoCapitalize="none" keyboardType="email-address" autoCorrect={false} autoComplete="email" />
      <TextField label="Password" icon="lock-closed-outline" value={password} onChangeText={setPassword}
        isPassword autoCapitalize="none" autoComplete="current-password" onSubmitEditing={submit} />
      {problem && <Banner kind="error" message={problem} />}
      <Button title="Log in" onPress={submit} loading={isSending} disabled={!email || !password} style={{ marginTop: 8 }} />
    </AuthFormLayout>
  );
}
