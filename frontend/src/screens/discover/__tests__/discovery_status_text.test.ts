// The radar card words: each discovery state gets the right status, and only a successful send counts as live.

import { discoveryStatusText } from "../discovery_status_text";

const ready = { hasLoadedPreference: true, hasPermission: true, isDiscoverable: true, problem: null, lastSentAt: new Date() }; // everything working

test("live only after a location reached the server", () => {
  expect(discoveryStatusText(ready)).toMatchObject({ isLive: true, status: "Live nearby" });
  expect(discoveryStatusText({ ...ready, lastSentAt: null })).toMatchObject({ isLive: false, status: "Starting" });
});

test("permission, pause and problems each explain themselves", () => {
  expect(discoveryStatusText({ ...ready, hasPermission: false }).status).toBe("Location access");
  expect(discoveryStatusText({ ...ready, isDiscoverable: false })).toMatchObject({ isLive: false, status: "Paused" });
  expect(discoveryStatusText({ ...ready, isDiscoverable: false, hasLoadedPreference: false }).status).toBe("Starting"); // never "Paused" at launch
  expect(discoveryStatusText({ ...ready, problem: "offline" })).toMatchObject({ isLive: false, status: "Connection issue" });
});
