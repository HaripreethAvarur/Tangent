// Deleting an account: explains what happens, asks for email and password again, then deletes everything.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useState } from "react"; // React tool for storing values

import { Banner } from "../../components/ui/Banner"; // warning and errors
import { Button } from "../../components/ui/Button"; // actions
import { TextField } from "../../components/ui/TextField"; // inputs
import { useAuth } from "../../context/AuthContext"; // token and sign out
import { MainStackParams } from "../../navigation/navigation_types"; // screen names
import { deleteMyAccount } from "../../server_calls/account_calls"; // POST /account/delete
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { AuthFormLayout } from "../onboarding/AuthFormLayout"; // same frame as login

export function DeleteAccountScreen({ navigation }: NativeStackScreenProps<MainStackParams, "DeleteAccount">) {
  const { loginToken, profile, signOut } = useAuth();
  const [email, setEmail] = useState<string>(profile?.email ?? "");
  const [password, setPassword] = useState<string>("");
  const [problem, setProblem] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState<boolean>(false);

  async function deleteEverything(): Promise<void> {
    setIsDeleting(true);
    try {
      await deleteMyAccount(loginToken, email.trim(), password);
      await signOut(); // back to the welcome screen; the account no longer exists
    } catch (error) { setProblem(problemMessage(error)); setIsDeleting(false); }
  }

  return (
    <AuthFormLayout title="Delete your account" subtitle="This cannot be undone." onBack={() => navigation.goBack()}
      footerText="Changed your mind?" footerAction="Keep my account" onFooterPress={() => navigation.goBack()}>
      <Banner kind="warning" message="Your account, interests, matches, chats, friendships, travel city and any events you created are deleted at once." />
      <TextField label="Email" icon="mail-outline" value={email} onChangeText={setEmail} autoCapitalize="none" keyboardType="email-address" />
      <TextField label="Password" icon="lock-closed-outline" value={password} onChangeText={setPassword} isPassword autoCapitalize="none" />
      {problem && <Banner kind="error" message={problem} />}
      <Button title="Delete everything" variant="danger" icon="trash-outline" onPress={deleteEverything} loading={isDeleting} disabled={!password} />
    </AuthFormLayout>
  );
}
