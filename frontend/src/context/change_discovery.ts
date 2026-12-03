// Turning discovery on or off. Pausing stops sends at once, lets a send already on its way finish, then deletes my location on the server.

import { saveDiscoverable } from "../saved_login/discoverable_preference"; // remember the switch
import { stopSharingLocation } from "../server_calls/location_calls"; // DELETE /location
import { DiscoveryPreference } from "./useDiscoveryPreference"; // switch state and refs

type ChangeTools = DiscoveryPreference & {
  loginToken: string;
  upload: { current: Promise<void> | null }; // the send in flight, if any
  resetStatus: () => void; // clear "last shared at" and old errors
};

export async function changeDiscovery(newValue: boolean, tools: ChangeTools): Promise<void> {
  const { changing, sharingEnabled, setIsChangingDiscovery, setPreferenceProblem, setIsDiscoverable, upload, loginToken } = tools;
  if (changing.current) return; // a change is already running
  changing.current = true;
  setIsChangingDiscovery(true);
  setPreferenceProblem(null);
  tools.resetStatus();
  if (!newValue) { // pausing takes effect before anything is awaited
    sharingEnabled.current = false;
    setIsDiscoverable(false);
  }
  try {
    const save = saveDiscoverable(newValue);
    if (newValue) { // resuming starts only once the choice is saved
      await save;
      sharingEnabled.current = true;
      setIsDiscoverable(true);
    } else {
      const remove = (upload.current ?? Promise.resolve()).catch(() => undefined) // wait for a send already on its way
        .then(() => stopSharingLocation(loginToken)); // then forget me on the server
      const [saved, removed] = await Promise.allSettled([save, remove]);
      if (saved.status === "rejected") setPreferenceProblem("Couldn't save your paused preference on this device.");
      if (removed.status === "rejected") setPreferenceProblem("Couldn't remove your last location. It will stop being used for matching once it expires.");
    }
  } catch {
    setPreferenceProblem("Couldn't save your discovery preference. Try again.");
  } finally {
    changing.current = false; // the switch can be used again
    setIsChangingDiscovery(false);
  }
}
