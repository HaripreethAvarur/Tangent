// The design system: every color, size and shadow the app uses lives here, so all screens look the same.

export const colors = {
  brand: "#5B4BFF", // Tangent violet: buttons, active tab, links
  brandDeep: "#3B2FD9", // darker end of the brand gradient
  brandSoft: "#EEECFF", // pale violet backgrounds for chips and highlights
  accent: "#FF5C8A", // warm pink for the buzz and celebrations
  background: "#F6F6FA", // app background behind cards
  surface: "#FFFFFF", // cards, sheets, inputs
  text: "#12121A", // main text
  textMuted: "#6B6B80", // secondary text
  textFaint: "#A3A3B5", // hints and placeholders
  border: "#E7E7EF", // thin lines around cards and inputs
  success: "#16A34A", // connected, saved, online
  successSoft: "#E8F7EE",
  danger: "#E5484D", // errors and destructive actions
  dangerSoft: "#FDECEC",
  warning: "#D97706",
  warningSoft: "#FEF4E6",
  white: "#FFFFFF",
};

export const gradients = {
  brand: [colors.brand, colors.brandDeep] as const, // main buttons and headers
  buzz: [colors.accent, colors.brand] as const, // the buzz and the reveal
};

export const spacing = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32 }; // the only gaps we use

export const radius = { sm: 8, md: 12, lg: 16, xl: 24, pill: 999 }; // corner roundness

export const typography = {
  hero: { fontSize: 34, fontWeight: "800" as const, letterSpacing: -0.5 }, // welcome screen
  title: { fontSize: 28, fontWeight: "800" as const, letterSpacing: -0.3 }, // screen titles
  heading: { fontSize: 20, fontWeight: "700" as const }, // card titles
  body: { fontSize: 16, fontWeight: "400" as const, lineHeight: 22 },
  bodyStrong: { fontSize: 16, fontWeight: "600" as const },
  small: { fontSize: 13, fontWeight: "500" as const },
  tiny: { fontSize: 11, fontWeight: "600" as const, letterSpacing: 0.4 }, // labels in capitals
};

export const shadow = {
  card: { shadowColor: "#1B1B3A", shadowOpacity: 0.06, shadowRadius: 12, shadowOffset: { width: 0, height: 4 }, elevation: 2 },
  lifted: { shadowColor: "#1B1B3A", shadowOpacity: 0.16, shadowRadius: 24, shadowOffset: { width: 0, height: 10 }, elevation: 8 },
};
