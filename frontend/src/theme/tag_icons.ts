// One icon per interest tag, so tags are recognisable at a glance.

import { Ionicons } from "@expo/vector-icons"; // icon set bundled with Expo

type IconName = React.ComponentProps<typeof Ionicons>["name"];

const TAG_ICONS: Record<string, IconName> = {
  "AI and machine learning": "hardware-chip-outline",
  startups: "rocket-outline",
  music: "musical-notes-outline",
  basketball: "basketball-outline",
  soccer: "football-outline",
  cricket: "baseball-outline",
  hiking: "trail-sign-outline",
  coffee: "cafe-outline",
  photography: "camera-outline",
  gaming: "game-controller-outline",
  cooking: "restaurant-outline",
  reading: "book-outline",
  film: "film-outline",
  "open source": "git-branch-outline",
  robotics: "construct-outline",
  chess: "extension-puzzle-outline",
  running: "walk-outline",
  art: "color-palette-outline",
  travel: "airplane-outline",
  volunteering: "heart-outline",
};

export function iconForTag(tag: string): IconName {
  return TAG_ICONS[tag] ?? "pricetag-outline"; // any new tag still gets a sensible icon
}
