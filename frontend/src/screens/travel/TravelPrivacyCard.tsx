// Plain-language promises for travel mode: what is shared, with whom, and for how long.

import { PromiseCard } from "../../components/ui/PromiseCard"; // the card layout

export function TravelPrivacyCard() {
  return (
    <PromiseCard title="How travel mode protects you" promises={[
      { icon: "phone-portrait-outline", text: "Your city is worked out on your phone. Only the city name is sent, never your location." },
      { icon: "people-outline", text: "Only friends see it, and only if they are travelling to your city." },
      { icon: "trash-outline", text: "Turning both switches off deletes it at once. It also disappears after 12 hours." },
    ]} />
  );
}
