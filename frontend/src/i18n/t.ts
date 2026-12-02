// Translations: t("buzz.yes") gives the text in the phone's language, falling back to English.
// To add a language: copy translations/es.ts, translate, and add it to LANGUAGES below.

import { getLocales } from "expo-localization"; // the phone's preferred languages

import { english, TranslationKey } from "./translations/en"; // base language, every key
import { spanish } from "./translations/es"; // Spanish

const LANGUAGES: Record<string, Partial<Record<TranslationKey, string>>> = { en: english, es: spanish };

const phoneLanguage = getLocales()[0]?.languageCode ?? "en"; // for example "es" on a Spanish phone
const chosen = LANGUAGES[phoneLanguage] ?? english; // languages we do not have yet use English

// The text for a key, with {placeholders} filled in from values.
export function t(key: TranslationKey, values: Record<string, string | number> = {}): string {
  const template = chosen[key] ?? english[key]; // a missing translation falls back to English
  return template.replace(/\{(\w+)\}/g, (placeholder, name: string) => String(values[name] ?? placeholder));
}
