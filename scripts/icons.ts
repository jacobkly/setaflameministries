/**
 * Makes the icons that can't be an SVG from public/favicon.svg: the iPhone and Android home screens
 * and older browsers. Run it again when the flame changes: node scripts/icons.ts
 */
import { readFile, writeFile } from "node:fs/promises";
import sharp from "sharp";

const favicon = await readFile("public/favicon.svg", "utf8");
const ground = favicon.match(/fill="(#[0-9a-f]{6})"/)![1]!;
const flame = favicon.match(/<path fill="#[0-9a-f]{6}" fill-rule[^>]*>/)![0];

/** Phones cut the corners off, Android down to a circle, so the flame gets more room there. */
const roomy = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-564 -350 1900 1900"><path fill="${ground}" d="M-564-350h1900v1900h-1900z"/>${flame}</svg>`;

const png = (svg: string, size: number) =>
  sharp(Buffer.from(svg), { density: 300 }).resize(size, size).flatten({ background: ground }).png({ compressionLevel: 9 }).toBuffer();

await writeFile("public/apple-touch-icon.png", await png(roomy, 180));
await writeFile("public/icon-192.png", await png(roomy, 192));
await writeFile("public/icon-512.png", await png(roomy, 512));

// An .ico is a short list of sizes with a PNG for each.
const sizes = [16, 32, 48];
const pictures = await Promise.all(sizes.map((size) => png(favicon, size)));
const head = Buffer.alloc(6 + 16 * sizes.length);
head.writeUInt16LE(1, 2);
head.writeUInt16LE(sizes.length, 4);
let offset = head.length;
sizes.forEach((size, i) => {
  const at = 6 + 16 * i;
  head.writeUInt8(size, at);
  head.writeUInt8(size, at + 1);
  head.writeUInt16LE(1, at + 4);
  head.writeUInt16LE(32, at + 6);
  head.writeUInt32LE(pictures[i]!.length, at + 8);
  head.writeUInt32LE(offset, at + 12);
  offset += pictures[i]!.length;
});
await writeFile("public/favicon.ico", Buffer.concat([head, ...pictures]));
