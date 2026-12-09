import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const load = (lang) => JSON.parse(readFileSync(new URL(`../../app/static/i18n/${lang}.json`, import.meta.url), "utf8"));

test("English and French (Canada) have the same keys and value types", () => {
  const en = load("en");
  const fr = load("fr-CA");
  assert.deepEqual(Object.keys(fr).sort(), Object.keys(en).sort());
  for (const key of Object.keys(en)) {
    assert.equal(Array.isArray(fr[key]), Array.isArray(en[key]), key);
    if (Array.isArray(en[key])) assert.equal(fr[key].length, en[key].length, key);
  }
});

test("placeholders match between languages", () => {
  const en = load("en");
  const fr = load("fr-CA");
  const vars = (s) => (typeof s === "string" ? (s.match(/\{\w+\}/g) ?? []).sort() : []);
  for (const key of Object.keys(en)) assert.deepEqual(vars(fr[key]), vars(en[key]), key);
});
