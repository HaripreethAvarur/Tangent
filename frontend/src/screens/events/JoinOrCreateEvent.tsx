// Not in an event yet: join one with a code, or create one and get a code to share.

import { useState } from "react"; // React tool for storing values
import { StyleSheet, Text } from "react-native"; // building blocks

import { Banner } from "../../components/ui/Banner"; // errors
import { Button } from "../../components/ui/Button"; // actions
import { Card } from "../../components/ui/Card"; // panels
import { SegmentedControl } from "../../components/ui/SegmentedControl"; // event length
import { TextField } from "../../components/ui/TextField"; // inputs
import { ToggleRow } from "../../components/ui/ToggleRow"; // online or in person
import { colors, spacing, typography } from "../../theme/theme"; // design system

const LENGTHS = [{ key: "1", label: "1 day" }, { key: "2", label: "2 days" }, { key: "3", label: "3 days" }, { key: "7", label: "1 week" }];

type Props = { onJoin: (code: string) => Promise<void>; onCreate: (name: string, days: number, isOnline: boolean) => Promise<void>; problem: string | null };

export function JoinOrCreateEvent({ onJoin, onCreate, problem }: Props) {
  const [code, setCode] = useState<string>("");
  const [eventName, setEventName] = useState<string>("");
  const [lengthKey, setLengthKey] = useState<string>("1");
  const [isOnline, setIsOnline] = useState<boolean>(false); // online: attendees match wherever they are
  const [busyAction, setBusyAction] = useState<"join" | "create" | null>(null); // which button shows a spinner

  async function run(action: "join" | "create", work: () => Promise<void>): Promise<void> {
    setBusyAction(action);
    await work().finally(() => setBusyAction(null));
  }

  return (
    <>
      {problem && <Banner kind="error" message={problem} />}
      <Card style={styles.card}>
        <Text style={styles.title}>Join an event</Text>
        <Text style={styles.muted}>Enter the code the organiser shared. You will only meet people at this event.</Text>
        <TextField label="Event code" icon="key-outline" value={code} onChangeText={(typed) => setCode(typed.toUpperCase())}
          placeholder="K7MPQ2" autoCapitalize="characters" autoCorrect={false} maxLength={9} />
        <Button title="Join event" icon="enter-outline" loading={busyAction === "join"} disabled={code.replace(/\s|-/g, "").length < 6}
          onPress={() => run("join", () => onJoin(code))} />
      </Card>
      <Card style={styles.card}>
        <Text style={styles.title}>Create an event</Text>
        <Text style={styles.muted}>Running a conference, meetup or club night? Create it and share the code.</Text>
        <TextField label="Event name" icon="megaphone-outline" value={eventName} onChangeText={setEventName} placeholder="MHacks 2026" maxLength={60} />
        <Text style={styles.label}>How long does it run?</Text>
        <SegmentedControl segments={LENGTHS} selectedKey={lengthKey} onSelect={setLengthKey} />
        <ToggleRow icon="globe-outline" title="Online event" description="Attendees match wherever they are, for virtual or hybrid events"
          value={isOnline} onChange={setIsOnline} />
        <Button title="Create event" icon="add-circle-outline" variant="secondary" loading={busyAction === "create"}
          disabled={eventName.trim().length < 3} onPress={() => run("create", () => onCreate(eventName.trim(), Number(lengthKey), isOnline))} />
      </Card>
    </>
  );
}

const styles = StyleSheet.create({
  card: { gap: spacing.md },
  title: { ...typography.heading, color: colors.text },
  muted: { ...typography.small, color: colors.textMuted },
  label: { ...typography.small, color: colors.textMuted },
});
