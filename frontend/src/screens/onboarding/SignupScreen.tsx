// Create an account: first name, email and password.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useState } from "react"; // React tool for storing values

import { Banner } from "../../components/ui/Banner"; // error message
import { Button } from "../../components/ui/Button"; // main action
import { TextField } from "../../components/ui/TextField"; // inputs
import { useAuth } from "../../context/AuthContext"; // signIn after signup
import { AuthStackParams } from "../../navigation/navigation_types"; // screen names
import { signUp } from "../../server_calls/login_calls"; // POST /signup
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { AuthFormLayout } from "./AuthFormLayout"; // shared frame

export function SignupScreen({ navigation }: NativeStackScreenProps<AuthStackParams, "Signup">) {
  const { signIn } = useAuth();
  const [firstName, setFirstName] = useState<string>("");
  const [email, setEmail] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [problem, setProblem] = useState<string | null>(null);
  const [isSending, setIsSending] = useState<boolean>(false);
  const isComplete = firstName.trim() !== "" && email.includes("@") && password.length >= 8; // enables the button

  async function submit(): Promise<void> {
    setIsSending(true);
    setProblem(null);
    try {
      await signIn(await signUp(email.trim(), password, firstName.trim())); // the app moves on by itself
    } catch (error) {
      setProblem(problemMessage(error)); // for example "An account with this email already exists"
      setIsSending(false);
    }
  }

  return (
    <AuthFormLayout title="Create your account" subtitle="Only your first name is ever shown, and only after you both say yes."
      onBack={() => navigation.goBack()} footerText="Already have an account?" footerAction="Log in" onFooterPress={() => navigation.replace("Login")}>
      <TextField label="First name" icon="person-outline" value={firstName} onChangeText={setFirstName} placeholder="Hari" autoComplete="given-name" />
      <TextField label="Email" icon="mail-outline" value={email} onChangeText={setEmail} placeholder="you@umich.edu"
        autoCapitalize="none" keyboardType="email-address" autoCorrect={false} autoComplete="email" />
      <TextField label="Password" icon="lock-closed-outline" value={password} onChangeText={setPassword}
        placeholder="At least 8 characters" isPassword autoCapitalize="none" autoComplete="new-password" />
      {problem && <Banner kind="error" message={problem} />}
      <Button title="Create account" onPress={submit} loading={isSending} disabled={!isComplete} style={{ marginTop: 8 }} />
    </AuthFormLayout>
  );
}
