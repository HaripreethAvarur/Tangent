// The words on the radar card: a short status, a headline and one line of detail, for each discovery state.

type DiscoveryState = { hasLoadedPreference: boolean; hasPermission: boolean; isDiscoverable: boolean; problem: string | null; lastSentAt: Date | null };

type StatusText = { isLive: boolean; status: string; headline: string; detail: string };

export function discoveryStatusText({ hasLoadedPreference, hasPermission, isDiscoverable, problem, lastSentAt }: DiscoveryState): StatusText {
  const isLive = isDiscoverable && hasPermission && !!lastSentAt && !problem; // a location reached the server and nothing is wrong
  if (!hasPermission) return { isLive, status: "Location access", headline: "Find people nearby",
    detail: "Allow location while using Tangent to find people with shared interests." };
  if (!hasLoadedPreference) return { isLive, status: "Starting", headline: "Getting ready", // not "paused" while the saved switch loads
    detail: "Checking whether discovery is on." };
  if (!isDiscoverable) return { isLive, status: "Paused", headline: "Discovery paused",
    detail: "Tangent won't send new locations while discovery is paused." };
  if (problem) return { isLive, status: "Connection issue", headline: "Discovery interrupted",
    detail: "Tangent will try sharing your location again while the app is open." };
  if (!lastSentAt) return { isLive, status: "Starting", headline: "Getting your location",
    detail: "Keep Tangent open while we get your first location." };
  const sentTime = lastSentAt.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }); // for example 3:42 PM
  return { isLive, status: "Live nearby", headline: "Looking for people nearby",
    detail: `Last shared at ${sentTime}. Keep Tangent open to stay discoverable.` };
}
