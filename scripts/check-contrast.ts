/** Checks WCAG AA contrast for every color pair the design allows, in every token file. */
import { readFile } from "node:fs/promises";
import path from "node:path";
import { listFiles } from "./privacy-rules.ts";

const TEXT = 4.5;
const GRAPHIC = 3;

/** [foreground, background, minimum]. A pair that isn't listed here isn't allowed. */
const PAIRS: [string, string, number][] = [
  ["text", "bg", TEXT],
  ["text", "bg-raised", TEXT],
  ["text-muted", "bg", TEXT],
  ["text-muted", "bg-raised", TEXT],
  ["accent", "bg", TEXT],
  ["accent", "bg-raised", TEXT],
  ["accent-glow", "bg", TEXT],
  ["accent-glow", "bg-raised", TEXT],
  ["on-accent", "accent", TEXT],
  ["on-accent", "accent-glow", TEXT],
  ["on-accent", "text", TEXT],
  ["on-warm", "bg-warm", TEXT],
  ["focus", "bg", GRAPHIC],
  ["focus", "bg-raised", GRAPHIC],
  ["status-funded", "bg", TEXT],
  ["status-partial", "bg", TEXT],
  ["status-open", "bg", TEXT],
];

export function luminance(hex: string): number {
  const [r, g, b] = [1, 3, 5].map((start) => {
    const channel = parseInt(hex.slice(start, start + 2), 16) / 255;
    return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

export function contrast(a: string, b: string): number {
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
}

const verbose = process.argv.includes("--table");
let failed = false;

for (const file of await listFiles("src/styles")) {
  if (!file.endsWith("tokens.css")) continue;
  const css = await readFile(file, "utf8");
  const colors = new Map(
    [...css.matchAll(/--([\w-]+):\s*(#[0-9a-f]{6});/gi)].map(([, name, hex]) => [name, hex]),
  );
  if (verbose) console.log(`\n${path.basename(file)}`);

  for (const [front, back, minimum] of PAIRS) {
    const a = colors.get(front);
    const b = colors.get(back);
    const ratio = a && b ? contrast(a, b) : 0;
    const passes = ratio >= minimum;
    if (!passes) {
      failed = true;
      console.error(`${file}: ${front} on ${back} is ${ratio.toFixed(2)}:1, needs ${minimum}:1`);
    } else if (verbose) {
      console.log(`  ${front} on ${back}: ${ratio.toFixed(2)}:1`);
    }
  }
}

if (failed) process.exitCode = 1;
else console.log("Contrast check passed.");
