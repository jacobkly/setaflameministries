import assert from "node:assert/strict";
import { test } from "node:test";
import * as schemas from "../src/content/schemas.ts";
import { findProblems } from "../src/content/integrity.ts";

const ok = (schema: { safeParse: (v: unknown) => { success: boolean } }, value: unknown) =>
  schema.safeParse(value).success;
const without = (value: object, key: string) =>
  Object.fromEntries(Object.entries(value).filter(([name]) => name !== key));

const stat = { label: "Countries", value: 4, source: "Ministry records", asOf: "2026-12-16" };
const media = {
  file: "kiln.jpg",
  alt: "A brick kiln",
  origin: "field",
  privacyLevel: "anonymous",
  consent: false,
  privacyReviewedBy: "Test reviewer",
  reviewedAt: "2026-12-16",
};

test("a stat needs a source and an as-of date", () => {
  assert.ok(ok(schemas.stat, stat));
  assert.ok(!ok(schemas.stat, without(stat, "source")));
  assert.ok(!ok(schemas.stat, { ...stat, source: "  " }));
  assert.ok(!ok(schemas.stat, without(stat, "asOf")));
  assert.ok(!ok(schemas.stat, { ...stat, asOf: "last year" }));
  assert.ok(ok(schemas.stat, { ...stat, asOf: "2021" }), "some sources only give a year");
});

test("an unknown fact must be a TODO that says what is missing", () => {
  assert.ok(ok(schemas.stat, { ...stat, asOf: "TODO: date from the leaders" }));
  assert.ok(!ok(schemas.stat, { ...stat, asOf: "TODO" }));
  assert.ok(!ok(schemas.stat, { ...stat, asOf: "TODO: " }));
});

test("media needs a privacy level", () => {
  assert.ok(ok(schemas.media, media));
  assert.ok(!ok(schemas.media, without(media, "privacyLevel")));
});

test("a field image needs a reviewer and a review date", () => {
  assert.ok(!ok(schemas.media, without(media, "privacyReviewedBy")));
  assert.ok(!ok(schemas.media, without(media, "reviewedAt")));
  assert.ok(ok(schemas.media, without({ ...media, origin: "us-shoot" }, "privacyReviewedBy")));
});

test("a field photo that still waits for its review can be shown", () => {
  assert.ok(ok(schemas.media, { ...media, privacyReviewedBy: "TODO: who checked it", reviewedAt: "TODO: the date" }));
});

test("only anonymous media can go without consent", () => {
  assert.ok(!ok(schemas.media, { ...media, privacyLevel: "name-changed" }));
  assert.ok(ok(schemas.media, { ...media, privacyLevel: "name-changed", consent: true }));
});

test("an AI illustration must say so in its caption", () => {
  const drawing = { ...media, origin: "ai-illustration" };
  assert.ok(!ok(schemas.media, drawing));
  assert.ok(!ok(schemas.media, { ...drawing, caption: "A kiln at dawn" }));
  assert.ok(ok(schemas.media, { ...drawing, caption: "Illustration: a kiln at dawn" }));
});

test("a giving unit has one kind of price, or none for any amount", () => {
  const unit = { label: "Free a family" };
  assert.ok(ok(schemas.givingUnit, { ...unit, rangeUsd: [250, 2000] }));
  assert.ok(ok(schemas.givingUnit, unit));
  assert.ok(!ok(schemas.givingUnit, { ...unit, rangeUsd: [250, 2000], amountUsd: 5 }));
  assert.ok(!ok(schemas.givingUnit, { ...unit, rangeUsd: [2000, 250] }));
});

test("an anonymous story can't carry a name", () => {
  const story = {
    title: "T",
    ministry: "freedom",
    country: "pakistan",
    privacyLevel: "anonymous",
    contentNote: false,
    publishedAt: new Date("2026-12-16"),
    mediaIds: ["flame"],
  };
  assert.ok(ok(schemas.story, story));
  assert.ok(!ok(schemas.story, { ...story, displayName: "Someone" }));
  assert.ok(!ok(schemas.story, { ...story, region: "North" }), "no field below country level");
});

test("references must point at something real", () => {
  const ministries = [{ id: "freedom", data: { statIds: ["missing"] } }];
  assert.equal(findProblems({ ministries, stats: [] }).length, 1);
  assert.equal(findProblems({ ministries, stats: [{ id: "missing", data: {} }] }).length, 0);
});

test("the parts of a church have to add up to its price", () => {
  const parts = (walls: number) => [
    { id: "walls", data: { tier: 2000, priceUsd: walls } },
    { id: "foundation", data: { tier: 2000, priceUsd: 450 } },
    { id: "benches", data: { tier: 10000, priceUsd: 10000 } },
  ];
  assert.deepEqual(findProblems({ buildingComponents: parts(1550) }), []);
  assert.equal(findProblems({ buildingComponents: parts(1500) }).length, 1);
});
