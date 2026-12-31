import assert from "node:assert/strict";
import { mkdir, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { after, before, test } from "node:test";
import sharp from "sharp";
import { buildPlaces, checkPrivacy, findPlaces, findUnreviewed, type MediaEntry } from "../scripts/privacy-rules.ts";

const places = buildPlaces(JSON.parse(await readFile("scripts/blocked-places.json", "utf8")));
let root: string;

before(async () => void (root = await mkdtemp(path.join(tmpdir(), "privacy-"))));
after(() => rm(root, { recursive: true, force: true }));

const blank = () =>
  sharp({ create: { width: 8, height: 8, channels: 3, background: "black" } }).jpeg();

/** Writes one built file, runs the check and returns what it found. */
async function check(name: string, body: Buffer | string, media: Record<string, MediaEntry> = {}) {
  const dir = await mkdtemp(path.join(root, "case-"));
  const builtDir = path.join(dir, "dist");
  const contentDir = path.join(dir, "content");
  await mkdir(builtDir);
  await mkdir(contentDir);
  await writeFile(path.join(builtDir, name), body);
  return checkPrivacy({ builtDir, contentDir, media, places });
}

const shoot = { photo: { file: "photo.jpg", origin: "us-shoot" } };

test("a clean, listed image passes", async () => {
  assert.deepEqual(await check("photo.a1b2.jpg", await blank().toBuffer(), shoot), []);
});

test("a photo that still holds GPS data fails", async () => {
  const photo = await blank()
    .withExif({ IFD3: { GPSLatitudeRef: "N", GPSLatitude: "1/1 2/1 3/1" } })
    .toBuffer();
  const problems = await check("photo.a1b2.jpg", photo, shoot);
  assert.equal(problems.length, 1);
  assert.match(problems[0], /exif/);
});

test("a video that still holds a location fails", async () => {
  const clip = Buffer.concat([Buffer.from("ftypisom"), Buffer.from("©xyz+00.0+000.0/", "latin1")]);
  const problems = await check("photo.mp4", clip, shoot);
  assert.match(problems.join(), /location data/);
});

test("an image with no media entry fails", async () => {
  assert.match((await check("other.jpg", await blank().toBuffer(), shoot)).join(), /no entry/);
});

test("only the home screen icons need no entry", async () => {
  const clean = await blank().toBuffer();
  assert.deepEqual(await check("icon-512.png", clean, shoot), []);
  assert.match((await check("icon-1024.png", clean, shoot)).join(), /no entry/);
  const tagged = await blank().withExif({ IFD0: { Copyright: "x" } }).toBuffer();
  assert.match((await check("icon-512.png", tagged, shoot)).join(), /exif/);
});

test("a picture in the repo that no page shows fails", async () => {
  const dir = await mkdtemp(path.join(root, "case-"));
  const [builtDir, contentDir, assetsDir] = ["dist", "content", "assets"].map((name) => path.join(dir, name));
  for (const folder of [builtDir, contentDir, assetsDir]) await mkdir(folder);
  const image = await blank().toBuffer();
  await writeFile(path.join(assetsDir, "photo.jpg"), image);
  await writeFile(path.join(assetsDir, "spare.jpg"), image);
  await writeFile(path.join(builtDir, "photo.a1b2.jpg"), image);
  const problems = await checkPrivacy({ builtDir, contentDir, assetsDir, media: shoot, places });
  assert.deepEqual(problems, ["assets/spare.jpg: no page shows it, so keep it in docs/ instead of the repo"]);
});

test("a field photo waits until it has both a name and a date", () => {
  const reviews: Partial<MediaEntry>[] = [
    {},
    { privacyReviewedBy: "Test reviewer" },
    { privacyReviewedBy: "Test reviewer", reviewedAt: "TODO: the date" },
    { privacyReviewedBy: "TODO: who checked it", reviewedAt: "2026-12-18" },
  ];
  const photo = { file: "photo.jpg", origin: "field" };
  for (const review of reviews) {
    assert.deepEqual(findUnreviewed({ photo: { ...photo, ...review } }), ["photo"]);
  }
  const approved = { ...photo, privacyReviewedBy: "Test reviewer", reviewedAt: "2026-12-18" };
  assert.deepEqual(findUnreviewed({ photo: approved, youth: shoot.photo }), []);
});

test("an inline image can't dodge the review", async () => {
  assert.match((await check("a.css", "a{src:url(data:image/png;base64,AA)}")).join(), /inline image/);
});

test("blocked places are caught in text and in file names", async () => {
  assert.match((await check("a.html", "<p>A church in lahore.</p>")).join(), /Lahore/);
  assert.match((await check("goa_trip.txt", "")).join(), /Goa/);
});

test("country names pass, and regions inside a country don't", () => {
  assert.deepEqual(findPlaces("Pakistan, India, Nepal and Bhutan, in South Asia", places), []);
  assert.deepEqual(findPlaces("A goal and a surat-like word: goals", buildPlaces({ a: ["Goa"] })), []);
  assert.equal(findPlaces("A village in East Nepal", places).length, 1);
  assert.equal(findPlaces("north-east india", places).length, 1);
});
