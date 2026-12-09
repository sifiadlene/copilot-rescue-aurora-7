// Minimal i18n: loads JSON dictionaries and fills [data-i18n] elements.

export const LANGUAGES = ["en", "fr-CA"];
const cache = {};
let current = { lang: "en", dict: {} };

export async function loadLanguage(lang) {
  if (!LANGUAGES.includes(lang)) lang = "en";
  if (!cache[lang]) {
    const res = await fetch(`/static/i18n/${lang}.json`);
    if (!res.ok) throw new Error(`Missing translations for ${lang}`);
    cache[lang] = await res.json();
  }
  current = { lang, dict: cache[lang] };
  document.documentElement.lang = lang;
  applyTranslations();
  return lang;
}

export function t(key, vars = {}) {
  const value = current.dict[key];
  if (value === undefined) return key;
  if (typeof value !== "string") return value;
  return value.replace(/\{(\w+)\}/g, (_, name) => (name in vars ? vars[name] : `{${name}}`));
}

export function currentLanguage() {
  return current.lang;
}

export function applyTranslations(root = document) {
  root.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
}
