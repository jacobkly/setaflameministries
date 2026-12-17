import assert from "node:assert/strict";
import { test } from "node:test";
import * as schemas from "../src/content/schemas.ts";
import { findProblems, projectParts } from "../src/content/integrity.ts";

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
    mediaIds: [],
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

test("two church projects can't share a Zeffy campaign", () => {
  const project = { country: "india", mediaIds: [], zeffyCampaignId: "abc", goalUsd: 0 };
  const problems = findProblems({
    countries: [{ id: "india", data: { statIds: [] } }],
    churchProjects: [
      { id: "one", data: project },
      { id: "two", data: project },
    ],
  });
  assert.equal(problems.length, 1);
  assert.match(problems[0], /share zeffyCampaignId/);
});

test("two unfinished projects can both have a TODO campaign", () => {
  const data = { country: "india", mediaIds: [], zeffyCampaignId: "TODO: campaign id", goalUsd: 0 };
  const countries = [{ id: "india", data: { statIds: [] } }];
  const churchProjects = [{ id: "one", data }, { id: "two", data }];
  assert.deepEqual(findProblems({ countries, churchProjects }), []);
});

test("the parts of a church have to add up to its goal", () => {
  const buildingComponents = [
    { id: "walls", data: { tier: 2000, priceUsd: 600, constructionOrder: 2 } },
    { id: "foundation", data: { tier: 2000, priceUsd: 400, constructionOrder: 1 } },
    { id: "benches", data: { tier: 10000, priceUsd: 900, constructionOrder: 1 } },
  ];
  const project = { country: "india", mediaIds: [], zeffyCampaignId: "a", tier: 2000, goalUsd: 1000 };
  const problems = (data: object) =>
    findProblems({
      countries: [{ id: "india", data: { statIds: [] } }],
      buildingComponents,
      churchProjects: [{ id: "one", data }],
    });

  assert.deepEqual(problems(project), []);
  assert.equal(problems({ ...project, goalUsd: 1200 }).length, 1);
  const componentOverrides = [{ componentId: "walls", priceUsd: 800 }];
  assert.deepEqual(problems({ ...project, goalUsd: 1200, componentOverrides }), []);
  assert.deepEqual(
    projectParts(project, buildingComponents).map(({ id }) => id),
    ["foundation", "walls"],
    "in the order they are built",
  );
});
