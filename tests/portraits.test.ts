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
  test(`${file} is black and white in the same frame as the others`, async () => {
    const image = sharp(path.join(DIR, file));
    const { width, height } = await image.metadata();
    assert.deepEqual({ width, height }, { width: 960, height: 1200 });

    const { data, info } = await image.removeAlpha().raw().toBuffer({ resolveWithObject: true });
    let colour = 0;
    for (let i = 0; i < data.length; i += info.channels) {
      colour = Math.max(colour, Math.abs(data[i] - data[i + 1]), Math.abs(data[i + 1] - data[i + 2]));
    }
    assert.ok(colour <= 2, `has colour in it (channels differ by up to ${colour})`);
  });
}
