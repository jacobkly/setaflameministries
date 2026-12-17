/** Checks the three lab pages in the installed Chrome, then saves their screenshots. Needs a build. */
import { mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { gzipSync } from "node:zlib";
import { launch, serve, sleep, type Page } from "./chrome.ts";

const OUT = "docs/directions";
const STYLES = ["a", "b", "c"];
const HEIGHTS: Record<number, number> = { 320: 568, 375: 812, 768: 1024, 1440: 900 };
const BEATS = {
  "1-darkness": ".opening",
  "2-a-spark": "#story",
  "3-freedom": "#work article:nth-of-type(1)",
  "3-pastors": "#work article:nth-of-type(2)",
  "3-churches": "#work article:nth-of-type(3)",
  "4-where": "#where",
  "5-proof": ".proof",
  "6-your-part": ".part, .give",
};
const MAX_FONTS = 4;
const MAX_SCRIPT_KB = 150;
const MAX_SHIFT = 0.1;

const axe = await readFile(createRequire(import.meta.url).resolve("axe-core/axe.min.js"), "utf8");
const server = await serve("dist");
const chrome = await launch();
let failures = 0;

function report(style: string, check: string, problems: string[], detail = "") {
  failures += problems.length;
  console.log(`${problems.length ? "✗" : "✓"} ${style} ${check}${detail && `: ${detail}`}`);
  for (const problem of problems) console.log(`    ${problem}`);
}

interface Options {
  width: number;
  reduced?: boolean;
  scripts?: boolean;
}

/** Opens a style and collects everything the browser complains about on the way. */
async function visit(style: string, { width, reduced = false, scripts = true }: Options) {
  const page = await chrome.newPage();
  const errors: string[] = [];
  const files: { url: string; type: string }[] = [];
  page.on("Runtime.exceptionThrown", ({ exceptionDetails: e }) =>
    errors.push(e.exception?.description ?? e.text),
  );
  page.on("Log.entryAdded", ({ entry }) => {
    if (entry.level === "error") errors.push(`${entry.text} ${entry.url ?? ""}`);
  });
  page.on("Network.responseReceived", ({ response, type }) =>
    files.push({ url: response.url, type }),
  );
  await page.send("Log.enable");
  await page.send("Network.enable");
  await page.size(width, HEIGHTS[width]);
  await page.send("Emulation.setScriptExecutionDisabled", { value: !scripts });
  await page.send("Emulation.setEmulatedMedia", {
    features: [{ name: "prefers-reduced-motion", value: reduced ? "reduce" : "no-preference" }],
  });
  await page.open(`${server.url}/lab/${style}/`);
  await page.evaluate("document.fonts.ready.then(() => true)");
  await sleep(1500);
  return { page, errors, files };
}

const jpeg = { format: "jpeg", quality: 88 };

async function scrollTo(page: Page, target: number) {
  const start = await page.evaluate<number>("scrollY");
  for (let i = 1; i <= 10; i++) {
    const top = start + ((target - start) * i) / 10;
    await page.evaluate(`window.scrollTo({ top: ${top}, behavior: "instant" })`);
    await sleep(40);
  }
}

async function checkLayout(style: string) {
  const problems: string[] = [];
  for (const width of Object.keys(HEIGHTS).map(Number)) {
    const { page, errors } = await visit(style, { width, reduced: true });
    const overflow = await page.evaluate<number>(
      "document.documentElement.scrollWidth - document.documentElement.clientWidth",
    );
    if (overflow > 0) problems.push(`${width} px: scrolls sideways by ${overflow} px`);
    problems.push(...errors.map((error) => `${width} px: ${error}`));
    await page.close();
  }
  report(style, "fits every width with no errors", problems);
}

async function checkWeight(style: string) {
  const problems: string[] = [];
  const { page, errors, files } = await visit(style, { width: 375 });
  const size = async (type: string) => {
    let raw = 0;
    let zipped = 0;
    for (const { url } of files.filter((file) => file.type === type)) {
      const body = await readFile(path.join("dist", decodeURIComponent(new URL(url).pathname)));
      raw += body.length / 1000;
      zipped += gzipSync(body).length / 1000;
    }
    return { raw, zipped };
  };
  const scripts = await size("Script");
  const images = await size("Image");
  const media = await size("Media");
  const fonts = files.filter(({ type }) => type === "Font").length;
  const shift = await page.evaluate<number>(`new Promise((resolve) => {
    let total = 0;
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) if (!entry.hadRecentInput) total += entry.value;
    }).observe({ type: "layout-shift", buffered: true });
    setTimeout(() => resolve(total), 200);
  })`);
  if (scripts.raw > MAX_SCRIPT_KB) problems.push(`more than ${MAX_SCRIPT_KB} KB of JavaScript`);
  if (fonts > MAX_FONTS) problems.push(`more than ${MAX_FONTS} font files`);
  if (shift > MAX_SHIFT) problems.push("the layout moves while loading");
  problems.push(...errors);
  report(
    style,
    "first load on a phone",
    problems,
    `${scripts.raw.toFixed(0)} KB JavaScript (${scripts.zipped.toFixed(0)} KB zipped), ` +
      `${fonts} font files, ${images.raw.toFixed(0)} KB images, ${media.raw.toFixed(0)} KB video, ` +
      `layout shift ${shift.toFixed(3)}`,
  );
  await page.close();
}

async function checkAxe(style: string) {
  const problems: string[] = [];
  for (const width of [375, 1440]) {
    const { page } = await visit(style, { width, reduced: true });
    await page.evaluate(`${axe}; true`);
    problems.push(
      ...(await page.evaluate<string[]>(`axe.run().then(({ violations }) =>
        violations.flatMap(({ id, help, nodes }) =>
          nodes.map(({ target }) => "${width} px: " + id + ", " + help + ": " + target.join(" "))))`)),
    );
    await page.close();
  }
  report(style, "axe", problems);
}

/** The page has to be whole without JavaScript or motion. With reduced motion it also holds still. */
async function checkStill(style: string) {
  const whole = `[...document.querySelectorAll("main :is(h1, h2, h3, p, li, dt, dd, a, img)")]
    .filter((item) => {
      if (item.closest("[hidden], .print")) return false;
      const { width, height } = item.getBoundingClientRect();
      return !item.checkVisibility({ opacityProperty: true, visibilityProperty: true }) ||
        width * height === 0;
    })
    .map((item) => item.outerHTML.slice(0, 90))`;
  const states: Record<string, Options> = {
    "reduced motion": { width: 1440, reduced: true },
    "reduced motion, phone": { width: 375, reduced: true },
    "no JavaScript": { width: 1440, scripts: false },
    "no JavaScript, phone": { width: 375, scripts: false },
  };
  for (const [name, options] of Object.entries(states)) {
    const { page, errors } = await visit(style, options);
    const problems = (await page.evaluate<string[]>(whole)).map((item) => `hidden: ${item}`);
    const moving = !options.reduced ? [] : await page.evaluate<string[]>(`[
      ...document.getAnimations().filter((item) => item.playState === "running").map(String),
      ...[...document.querySelectorAll("video")].filter((item) => !item.paused).map(() => "video"),
      ...[...document.querySelectorAll("canvas")].map(() => "canvas"),
    ]`);
    problems.push(...moving.map((item) => `still moving: ${item}`), ...errors);
    report(style, name, problems);
    await page.close();
  }
}

/** Presses Tab through the whole page and looks at every stop. */
async function checkKeyboard(style: string) {
  for (const width of [375, 1440]) {
    const { page } = await visit(style, { width });
    const problems: string[] = [];
    const names: string[] = [];
    const press = async (key: string, code: number) => {
      const event = { key, code: key, windowsVirtualKeyCode: code };
      await page.send("Input.dispatchKeyEvent", { type: "rawKeyDown", ...event });
      await page.send("Input.dispatchKeyEvent", { type: "keyUp", ...event });
      await sleep(120);
    };
    const expected = await page.evaluate<number>(`[...document.querySelectorAll(
      "a[href], button, input")].filter((item) => item.checkVisibility() &&
      !item.matches(":disabled")).length`);
    for (let i = 0; i < expected + 5; i++) {
      await press("Tab", 9);
      const stop = await page.evaluate<null | Record<string, any>>(`(() => {
        const item = document.activeElement;
        if (!item || item === document.body || item.dataset.seen) return null;
        item.dataset.seen = "yes";
        const { outlineStyle, outlineWidth } = getComputedStyle(item);
        const box = item.getBoundingClientRect();
        const found = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
        return {
          name: item.textContent.trim() || item.name || item.outerHTML.slice(0, 60),
          ring: outlineStyle !== "none" && parseFloat(outlineWidth) >= 2,
          clear: !!found && (item.contains(found) || found.contains(item)),
          tall: box.height,
          inline: getComputedStyle(item).display === "inline",
        };
      })()`);
      if (!stop) break;
      names.push(stop.name);
      if (!stop.ring) problems.push(`no focus ring: ${stop.name}`);
      if (!stop.clear) problems.push(`covered or off screen: ${stop.name}`);
      if (stop.tall < 24) problems.push(`under 24 px tall: ${stop.name}`);
    }
    if (names.length < expected) problems.push(`reached ${names.length} of ${expected} controls`);
    if (width === 375) {
      await page.evaluate(`document.querySelector(".header-menu").focus()`);
      await press("Enter", 13);
      const open = `document.getElementById("menu").matches(":popover-open")`;
      await page.send("Input.dispatchKeyEvent", { type: "char", text: "\r" });
      await sleep(100);
      if (!(await page.evaluate<boolean>(open))) problems.push("Enter doesn't open the menu");
      await press("Escape", 27);
      if (await page.evaluate<boolean>(open)) problems.push("Escape doesn't close the menu");
    }
    report(style, `keyboard at ${width} px`, problems, `${names.length} stops`);
    await page.close();
  }
}

async function shoot(style: string) {
  for (const width of [375, 1440]) {
    const height = HEIGHTS[width];
    const still = await visit(style, { width, reduced: true });
    await still.page.evaluate(`document.querySelectorAll("img").forEach((i) => (i.loading = "eager"))`);
    await sleep(1200);
    const full = await still.page.evaluate<number>("document.documentElement.scrollHeight");
    const clip = { x: 0, y: 0, width, height: full, scale: 1 };
    await writeFile(
      `${OUT}/${style}-${width}-full.jpg`,
      await still.page.shot({ ...jpeg, captureBeyondViewport: true, clip }),
    );
    await still.page.close();

    const { page } = await visit(style, { width });
    await sleep(1500);
    for (const [beat, selector] of Object.entries(BEATS)) {
      const top = await page.evaluate<number>(`(() => {
        const box = document.querySelector("${selector}").getBoundingClientRect();
        const spare = Math.max(0, (${height} - box.height) / 2);
        return Math.max(0, Math.round(scrollY + box.top - spare));
      })()`);
      await scrollTo(page, top);
      await sleep(1800);
      await writeFile(`${OUT}/${style}-${width}-${beat}.jpg`, await page.shot(jpeg));
    }
    await page.close();
  }
}

try {
  for (const style of STYLES) {
    await checkLayout(style);
    await checkWeight(style);
    await checkAxe(style);
    await checkStill(style);
    await checkKeyboard(style);
  }
  if (!process.argv.includes("--check")) {
    await mkdir(OUT, { recursive: true });
    for (const style of STYLES) {
      for (const width of [375, 1440]) {
        for (const name of ["full", ...Object.keys(BEATS)]) {
          await rm(`${OUT}/${style}-${width}-${name}.jpg`, { force: true });
        }
      }
      await shoot(style);
    }
    console.log(`\nScreenshots are in ${OUT}/`);
  }
} finally {
  await chrome.close();
  server.close();
}
if (failures) {
  console.error(`\n${failures} ${failures === 1 ? "problem" : "problems"}`);
  process.exit(1);
}
