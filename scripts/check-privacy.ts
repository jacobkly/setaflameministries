/** Runs after `astro build` and fails it when something private would be published. */
import { readFile } from "node:fs/promises";
import { buildPlaces, checkPrivacy, findUnreviewed } from "./privacy-rules.ts";

const readJson = async (file: string) => JSON.parse(await readFile(file, "utf8"));

const media = await readJson("src/content/media.json");
const problems = await checkPrivacy({
  builtDir: "dist",
  contentDir: "src/content",
  assetsDir: "src/assets",
  media,
  places: buildPlaces(await readJson("scripts/blocked-places.json")),
});

const unreviewed = findUnreviewed(media);
if (unreviewed.length > 0) {
  console.warn(`${unreviewed.length} field photos still wait for a person to check them: ${unreviewed.join(", ")}`);
}

if (problems.length > 0) {
  console.error(`Privacy check failed:\n- ${problems.join("\n- ")}`);
  process.exitCode = 1;
} else {
  console.log("Privacy check passed.");
}
