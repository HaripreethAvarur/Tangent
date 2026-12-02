// Checks translations: placeholders are filled, and every Spanish key exists in English with the same placeholders.

import { t } from "../t"; // the function under test
import { english } from "../translations/en"; // base language
import { spanish } from "../translations/es"; // a translation

test("placeholders are filled in", () => {
  expect(t("reveal.title", { name: "Sam" })).toBe("You matched with Sam!"); // tests run in English
  expect(t("buzz.sharesMany", { count: 3 })).toBe("shares 3 of your interests");
});

test("translations only use keys that exist and keep their placeholders", () => {
  for (const [key, translated] of Object.entries(spanish)) {
    const original = english[key as keyof typeof english];
    expect(original).toBeDefined(); // no stray keys
    expect(translated.match(/\{\w+\}/g) ?? []).toEqual(original.match(/\{\w+\}/g) ?? []); // same placeholders
  }
});
