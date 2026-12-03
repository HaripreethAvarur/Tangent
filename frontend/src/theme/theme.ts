// The design system: every color, size and shadow the app uses lives here, so all screens look the same.

export const colors = {
  brand: "#5941C6", // Tangent violet: buttons, active tab, links
  brandDeep: "#402798", // darker end of the brand gradient
  brandSoft: "#EEE8FC", // pale violet backgrounds for chips and highlights
  accent: "#FF5C8A", // warm pink for the buzz and celebrations
  background: "#F7F5FC", // app background behind cards
  surface: "#FFFFFF", // cards, sheets, inputs
  text: "#201931", // main text
  textMuted: "#62586F", // secondary text
  textFaint: "#746981", // hints and placeholders
  border: "#E7E0F1", // thin lines around cards and inputs
  success: "#16A34A", // connected, saved, online
  successSoft: "#E8F7EE",
  danger: "#BC303F", // errors and destructive actions
  dangerSoft: "#FDECEC",
  warning: "#D97706",
  warningSoft: "#FEF4E6",
  white: "#FFFFFF",
  onHeroText: "#E4D9FF", // soft lilac text on the dark radar card
  live: "#BCF4D7", // mint dot when discovery is live
  heroPill: "#FFFFFF1C", // see-through pill on the dark radar card
  radarLine: "#CBB7FF24", // faint crosshair lines on the radar
  radarOrbit: "#CBB7FF40", // faint rings on the radar
  radarPulse: "#B6A3FF", // the ring that pulses outward
  radarCentreEdge: "#D9CBFF80", // thin edge around the radar centre
};

export const gradients = {
  brand: [colors.brand, colors.brandDeep] as const, // main buttons and headers
  backgroundHero: ["#19143A", "#2D205B", "#42306F"] as const, // dark night violet: welcome screen and radar card
  radarIdle: ["#65568D", "#413461"] as const, // muted radar centre while not live
  buzz: [colors.accent, colors.brand] as const, // the buzz and the reveal
};

export const spacing = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32 }; // the only gaps we use

export const radius = { sm: 8, md: 12, lg: 18, xl: 26, pill: 999 }; // corner roundness

export const typography = {
  hero: { fontSize: 34, fontWeight: "800" as const, letterSpacing: -0.5 }, // welcome screen
  title: { fontSize: 34, fontWeight: "800" as const, letterSpacing: -1.1 }, // screen titles
  heading: { fontSize: 20, fontWeight: "700" as const }, // card titles
  body: { fontSize: 16, fontWeight: "400" as const, lineHeight: 22 },
  bodyStrong: { fontSize: 16, fontWeight: "600" as const },
  small: { fontSize: 13, fontWeight: "500" as const },
  tiny: { fontSize: 11, fontWeight: "600" as const, letterSpacing: 0.4 }, // labels in capitals
};

export const shadow = {
  card: { shadowColor: "#1B1B3A", shadowOpacity: 0.045, shadowRadius: 10, shadowOffset: { width: 0, height: 3 }, elevation: 1 },
  lifted: { shadowColor: "#1B1B3A", shadowOpacity: 0.16, shadowRadius: 24, shadowOffset: { width: 0, height: 10 }, elevation: 8 },
};
