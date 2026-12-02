// People I blocked, with Unblock. The people who blocked me are never shown.

import { NativeStackScreenProps } from "@react-navigation/native-stack"; // screen props type
import { useCallback, useEffect, useState } from "react"; // React tools

import { Banner } from "../../components/ui/Banner"; // errors
import { Button } from "../../components/ui/Button"; // unblock
import { EmptyState } from "../../components/ui/EmptyState"; // nobody blocked
import { ListRow } from "../../components/ui/ListRow"; // one person
import { useAuth } from "../../context/AuthContext"; // token
import { useUpdates } from "../../context/UpdatesContext"; // the chat comes back
import { MainStackParams } from "../../navigation/navigation_types"; // screen names
import { problemMessage } from "../../server_calls/problem_message"; // readable errors
import { BlockedPerson, getSafetyOverview, unblock } from "../../server_calls/safety_calls"; // list and unblock
import { AuthFormLayout } from "../onboarding/AuthFormLayout"; // same frame as other settings screens

export function BlockedPeopleScreen({ navigation }: NativeStackScreenProps<MainStackParams, "BlockedPeople">) {
  const { loginToken } = useAuth();
  const { checkNow } = useUpdates();
  const [blocked, setBlocked] = useState<BlockedPerson[] | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  const load = useCallback(() => {
    getSafetyOverview(loginToken).then((overview) => setBlocked(overview.blocked)).catch((error) => setProblem(problemMessage(error)));
  }, [loginToken]);
  useEffect(load, [load]);

  async function undo(person: BlockedPerson): Promise<void> {
    await unblock(loginToken, person.block_id).catch((error) => setProblem(problemMessage(error)));
    load();
    checkNow(); // the connection and chat reappear
  }

  return (
    <AuthFormLayout title="Blocked people" subtitle="They cannot match, chat or befriend you. They were never told."
      onBack={() => navigation.goBack()} footerText="Need help?" footerAction="Read the privacy page" onFooterPress={() => navigation.goBack()}>
      {problem && <Banner kind="error" message={problem} />}
      {blocked?.length === 0 && <EmptyState icon="shield-checkmark-outline" title="Nobody blocked" message="You can block someone from the ... menu in a chat." />}
      {blocked?.map((person) => (
        <ListRow key={person.block_id} name={person.first_name} subtitle="Blocked"
          right={<Button title="Unblock" variant="secondary" compact onPress={() => undo(person)} />} />
      ))}
    </AuthFormLayout>
  );
}
