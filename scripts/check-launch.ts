/** Fails while anything unfinished is left: TODOs, placeholders, lab pages, noindex. */
import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { listFiles } from "./privacy-rules.ts";

const problems: string[] = [];
for (const file of await listFiles("src/content")) {
  if (!/\.(md|json)$/.test(file)) continue;
  const text = await readFile(file, "utf8");
  const todos = text.match(/TODO: [^"\n]+/g) ?? [];
  problems.push(...todos.map((todo) => `${file}: ${todo}`));
  if (/placeholder: true/.test(text)) problems.push(`${file}: is a placeholder`);
}
if (existsSync("src/pages/lab")) problems.push("src/pages/lab: still here");
if (/noindex/.test(await readFile("src/layouts/Base.astro", "utf8"))) {
  problems.push("src/layouts/Base.astro: still tells search engines to stay away");
}

if (problems.length > 0) {
  console.error(`Not ready to launch, ${problems.length} left:\n- ${problems.join("\n- ")}`);
  process.exitCode = 1;
} else {
  console.log("Ready to launch.");
}
