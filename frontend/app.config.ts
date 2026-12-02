// The app's settings for Expo, built on app.json. Forks set their own Expo account and project here
// through environment variables, without editing any file (see docs/SELF_HOSTING.md).

import { ConfigContext, ExpoConfig } from "expo/config"; // Expo's types for this file

export default ({ config }: ConfigContext): ExpoConfig => {
  const projectId = process.env.EAS_PROJECT_ID ?? config.extra?.eas?.projectId; // fork: your own project id
  return {
    ...config,
    name: config.name ?? "Tangent",
    slug: config.slug ?? "tangent",
    owner: process.env.EXPO_OWNER ?? config.owner, // fork: your Expo account or team
    extra: { ...config.extra, eas: { projectId } },
    updates: { ...config.updates, url: `https://u.expo.dev/${projectId}` }, // published updates come from your project
  };
};
