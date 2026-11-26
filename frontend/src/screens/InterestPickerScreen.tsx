// Pick interest tags from the fixed list and save them to the profile.

import { useEffect, useState } from "react"; // React tools for running code and storing values
import { Button, ScrollView, StyleSheet, Text, View } from "react-native"; // screen building blocks

import { InterestTagButton } from "../components/InterestTagButton"; // one tappable tag
import { ServerProblem } from "../server_calls/call_server"; // the shape of a failed server call
import { getInterestTags, getProfile, updateProfile } from "../server_calls/profile_calls"; // server calls
import { screenStyles } from "./screen_styles"; // shared look

type Props = { loginToken: string; onSaved: () => void }; // onSaved moves on to the Nearby screen

export function InterestPickerScreen({ loginToken, onSaved }: Props) {
  const [allTags, setAllTags] = useState<string[]>([]); // every tag the server offers
  const [chosenTags, setChosenTags] = useState<string[]>([]); // what the user has selected
  const [firstName, setFirstName] = useState<string>(""); // needed when saving the profile
  const [problem, setProblem] = useState<string | null>(null); // error from the server, if any

  useEffect(() => {
    Promise.all([getInterestTags(loginToken), getProfile(loginToken)]) // load both at once
      .then(([tagList, profile]) => { setAllTags(tagList); setChosenTags(profile.interest_tags); setFirstName(profile.first_name); })
      .catch((error) => setProblem((error as ServerProblem).message));
  }, [loginToken]);

  function toggleTag(tag: string): void {
    setChosenTags(chosenTags.includes(tag) ? chosenTags.filter((chosen) => chosen !== tag) : [...chosenTags, tag]);
  }

  async function saveTags(): Promise<void> {
    try {
      await updateProfile(loginToken, firstName, chosenTags); // PUT /profile
      onSaved();
    } catch (error) {
      setProblem((error as ServerProblem).message);
    }
  }

  return (
    <ScrollView contentContainerStyle={screenStyles.screen}>
      <Text style={screenStyles.title}>What are you into?</Text>
      <Text style={screenStyles.centeredText}>Pick at least one. You only match with people who share one.</Text>
      <View style={styles.tagArea}>
        {allTags.map((tag) => <InterestTagButton key={tag} tag={tag} isChosen={chosenTags.includes(tag)} onPress={() => toggleTag(tag)} />)}
      </View>
      {problem && <Text style={screenStyles.problem}>{problem}</Text>}
      <Button title={`Save ${chosenTags.length} interest(s)`} onPress={saveTags} disabled={chosenTags.length === 0} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({ tagArea: { flexDirection: "row", flexWrap: "wrap", justifyContent: "center", marginVertical: 16 } });
