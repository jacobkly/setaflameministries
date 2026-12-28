import assert from "node:assert/strict";
import { readdir } from "node:fs/promises";
import path from "node:path";
import { test } from "node:test";
import sharp from "sharp";

const DIR = "src/assets/portraits";
const files = (await readdir(DIR)).filter((file) => /\.(webp|png|jpe?g|avif)$/.test(file));

test("there are portraits to check", () => assert.ok(files.length > 0));

// Every page shows the same photos, so every one of them has to be cut the same way.
for (const file of files) {
  test(`${file} is in the same frame as the others`, async () => {
    const { width, height } = await sharp(path.join(DIR, file)).metadata();
    assert.deepEqual({ width, height }, { width: 960, height: 1200 });
  });
}
