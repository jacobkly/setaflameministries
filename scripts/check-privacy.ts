/** Runs after `astro build` and fails it when something private would be published. */
import { readFile } from "node:fs/promises";
import { buildPlaces, checkPrivacy } from "./privacy-rules.ts";

const readJson = async (file: string) => JSON.parse(await readFile(file, "utf8"));

const problems = await checkPrivacy({
  builtDir: "dist",
  contentDir: "src/content",
  assetsDir: "src/assets",
  media: await readJson("src/content/media.json"),
  places: buildPlaces(await readJson("scripts/blocked-places.json")),
});

if (problems.length > 0) {
  console.error(`Privacy check failed:\n- ${problems.join("\n- ")}`);
  process.exitCode = 1;
} else {
  console.log("Privacy check passed.");
}
