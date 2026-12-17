/** Fails while anything unfinished is left: TODOs, made-up numbers, placeholders, noindex. */
import { readFile } from "node:fs/promises";
import { listFiles } from "./privacy-rules.ts";

const problems: string[] = [];
for (const file of await listFiles("src")) {
  if (!/\.(md|json|astro)$/.test(file)) continue;
  const text = await readFile(file, "utf8");
  // Code that only passes a TODO on, as in `TODO: ${line}`, isn't one itself.
  const todos = text.match(/TODO: (?!\$)[^"<\n]+/g) ?? [];
  problems.push(...todos.map((todo) => `${file}: ${todo}`));
  if (/^placeholder: true$/m.test(text)) problems.push(`${file}: is a placeholder`);
  const samples = text.match(/"sample": true/g)?.length ?? 0;
  if (samples > 0) problems.push(`${file}: ${samples} entries are made up (sample: true)`);
}
if (/noindex/.test(await readFile("src/layouts/Base.astro", "utf8"))) {
  problems.push("src/layouts/Base.astro: still tells search engines to stay away");
}
if (/^Disallow: \/$/m.test(await readFile("public/robots.txt", "utf8"))) {
  problems.push("public/robots.txt: still tells search engines to stay away");
}

if (problems.length > 0) {
  console.error(`Not ready to launch, ${problems.length} left:\n- ${problems.join("\n- ")}`);
  process.exitCode = 1;
} else {
  console.log("Ready to launch.");
}
