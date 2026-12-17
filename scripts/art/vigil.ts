/** Saves every moment of direction C as a still image. Run: node scripts/art/vigil.ts */
import { readFile, writeFile } from "node:fs/promises";
import { stripTypeScriptTypes } from "node:module";
import { launch, serve } from "../chrome.ts";

const OUT = "src/assets/lab";
const code = stripTypeScriptTypes(await readFile("src/lab/vigil.ts", "utf8"));
const tokens = await readFile("src/styles/lab/c.tokens.css", "utf8");
const background = /--bg: (#\w{6});/.exec(tokens)![1];
const module = `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`;

const server = await serve(OUT);
const chrome = await launch();
try {
  const page = await chrome.newPage();
  await page.open(`${server.url}/c-flame.webp`);
  const stills = await page.evaluate<[string, string][]>(`(async () => {
    const { draw, moments } = await import("${module}");
    const load = async (name) => {
      const image = new Image();
      image.src = "/c-" + name + ".webp";
      await image.decode();
      return image;
    };
    const [flame, wax, field] = await Promise.all(["flame", "wax", "field"].map(load));
    const canvas = Object.assign(document.createElement("canvas"), { width: 1200, height: 1500 });
    const context = canvas.getContext("2d");
    const frame = { x: 0, y: 0, width: 1200, height: 1500 };
    return Object.entries(moments).map(([name, moment]) => {
      draw(context, { flame, wax, field }, frame, moment, "${background}");
      return [name, canvas.toDataURL("image/webp", 0.88).split(",")[1]];
    });
  })()`);
  for (const [name, data] of stills) {
    await writeFile(`${OUT}/c-${name}.webp`, Buffer.from(data, "base64"));
    console.log(`c-${name}.webp`);
  }
} finally {
  await chrome.close();
  server.close();
}
