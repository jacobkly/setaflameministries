/**
 * Opens every built page in the installed Chrome and checks it. Needs a build.
 *
 *   npm run check:pages                     every page
 *   npm run check:pages -- /give /pray      only these
 *   npm run check:pages -- --shots          also saves a picture of each page in docs/screens/
 */
import { glob, mkdir, readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { gzipSync } from "node:zlib";
import { launch, serve, sleep, type Page } from "./chrome.ts";

const OUT = "docs/screens";
const HEIGHTS: Record<number, number> = { 320: 568, 375: 812, 768: 1024, 1024: 768, 1440: 900 };
/** Shown one at a time, by hovering or by picking a size. CSS does that, so nothing is lost. */
const SWAPS = ".works .print, .builder :is(.drawing, .list)";
const MAX_FONTS = 4;
const MAX_SCRIPT_KB = 150;
const MAX_SHIFT = 0.1;
/** Browsers open side by side, so the whole site takes minutes and not half an hour. */
const BROWSERS = 4;

interface Options {
  width: number;
  /** As if the visitor had turned the animations off in the footer. */
  still?: boolean;
  scripts?: boolean;
}

const args = process.argv.slice(2);
const shots = args.includes("--shots");
const wanted = args.filter((arg) => !arg.startsWith("--"));
const files = await Array.fromAsync(glob("**/*.html", { cwd: "dist" }));
const built = files.map((file) => `/${file.replaceAll("\\", "/").replace(/(^|\/)index\.html$/, "")}`).sort();
const unknown = wanted.filter((route) => !built.includes(route));
if (unknown.length || !built.length) throw new Error(`Not in dist/: ${unknown.join(", ") || "any page"}`);
const routes = wanted.length ? wanted : built;

const axe = await readFile(createRequire(import.meta.url).resolve("axe-core/axe.min.js"), "utf8");
const server = await serve("dist");
/** Everything wrong with one page, by check. */
type Problems = Record<string, string[]>;

/** Opens a page and collects everything the browser complains about on the way. */
async function visit(chrome: Chrome, route: string, { width, still = false, scripts = true }: Options) {
  const page = await chrome.newPage();
  const errors: string[] = [];
  const loaded: { url: string; type: string }[] = [];
  page.on("Runtime.exceptionThrown", ({ exceptionDetails: e }) =>
    errors.push(e.exception?.description ?? e.text),
  );
  page.on("Log.entryAdded", ({ entry }) => {
    if (entry.level === "error") errors.push(`${entry.text} ${entry.url ?? ""}`);
  });
  page.on("Network.responseReceived", ({ response, type }) => loaded.push({ url: response.url, type }));
  await page.send("Log.enable");
  await page.send("Network.enable");
  await page.size(width, HEIGHTS[width]!);
  await page.send("Emulation.setFocusEmulationEnabled", { enabled: true });
  await page.send("Emulation.setScriptExecutionDisabled", { value: !scripts });
  await page.send("Page.addScriptToEvaluateOnNewDocument", {
    source: `localStorage.motion = "${still ? "off" : "on"}"`,
  });
  await page.open(server.url + route);
  await page.evaluate("document.fonts.ready.then(() => true)");
  await sleep(700);
  return { page, errors, loaded };
}
type Chrome = Awaited<ReturnType<typeof launch>>;

async function checkLayout(chrome: Chrome, route: string) {
  const problems: string[] = [];
  for (const width of Object.keys(HEIGHTS).map(Number)) {
    const { page, errors } = await visit(chrome, route, { width, still: true });
    const overflow = await page.evaluate<number>(
      "document.documentElement.scrollWidth - document.documentElement.clientWidth",
    );
    if (overflow > 0) problems.push(`${width} px: scrolls sideways by ${overflow} px`);
    const cut = await page.evaluate<string[]>(`[...document.querySelectorAll(
      "main :is(h1, h2, h3, p, li, dt, dd, label, a, button), footer *")]
      .filter((item) => {
        const { left, right, width } = item.getBoundingClientRect();
        return width > 1 && item.checkVisibility() && (left < -1 || right > innerWidth + 1);
      })
      .map((item) => item.textContent.trim().slice(0, 60))`);
    problems.push(...cut.map((text) => `${width} px: runs off the side: ${text}`));
    const wide = await page.evaluate<string[]>(`[...document.querySelectorAll(
      "main :is(h1, h2, h3, p, dt, dd, button, .button):not(.hidden-label)")]
      .filter((item) => {
        if (!item.checkVisibility() || getComputedStyle(item).display.startsWith("inline")) return false;
        // Words only screen readers hear sit outside on purpose.
        const texts = document.createTreeWalker(item, NodeFilter.SHOW_TEXT);
        let right = -Infinity;
        while (texts.nextNode()) {
          if (texts.currentNode.parentElement.closest(".hidden-label")) continue;
          const words = document.createRange();
          words.selectNodeContents(texts.currentNode);
          right = Math.max(right, words.getBoundingClientRect().right);
        }
        return right > item.getBoundingClientRect().right + 1;
      })
      .map((item) => item.textContent.trim().slice(0, 60))`);
    problems.push(...wide.map((text) => `${width} px: a word is wider than its column: ${text}`));
    const soft = await page.evaluate<string[]>(`Promise.all([...document.querySelectorAll(".photo img")].map(async (image) => {
      // The largest copy of the one shown: the photo has no more detail than that.
      const set = [...image.parentElement.querySelectorAll("source")].find((item) => !item.media || matchMedia(item.media).matches);
      const file = new Image();
      file.src = set.srcset.split(", ").at(-1).split(" ")[0];
      await file.decode();
      const { width, height } = image.getBoundingClientRect();
      const shown = Math.max(width, (height * file.naturalWidth) / file.naturalHeight);
      return shown > file.naturalWidth ? file.src.split("/").at(-1).split(".")[0] + " is " + Math.round(shown) + " px wide and has only " + file.naturalWidth : "";
    })).then((found) => found.filter(Boolean))`);
    problems.push(...soft.map((text) => `${width} px: a photo is stretched: ${text}`));
    problems.push(...errors.map((error) => `${width} px: ${error}`));
    await page.close();
  }
  return problems;
}

/** A title, a description, one h1, one way on, and links that lead somewhere. */
async function checkBasics(chrome: Chrome, route: string) {
  const { page } = await visit(chrome, route, { width: 1440, still: true });
  const facts = await page.evaluate<Record<"title" | "description" | "image", string> & { h1: number }>(`({
    title: document.title,
    description: document.querySelector('meta[name="description"]')?.content ?? "",
    image: document.querySelector('meta[property="og:image"]')?.content ?? "",
    h1: document.querySelectorAll("h1").length,
  })`);
  const problems: string[] = [];
  if (facts.h1 !== 1) problems.push(`${facts.h1} h1 headings`);
  for (const name of ["title", "description"] as const) {
    if (!facts[name]) problems.push(`no ${name}`);
    const twin = seen[name].get(facts[name]);
    if (twin) problems.push(`same ${name} as ${twin}`);
    seen[name].set(facts[name], route);
  }
  if (!facts.image || !(await exists(new URL(facts.image).pathname))) problems.push("no share image");

  const links = await page.evaluate<string[]>(
    `[...new Set([...document.querySelectorAll("a[href]")].map((item) => item.getAttribute("href")))]`,
  );
  for (const link of links) {
    if (link.startsWith("#")) {
      if (!(await page.evaluate<boolean>(`!!document.getElementById("${link.slice(1)}")`))) {
        problems.push(`nothing has the id ${link}`);
      }
    } else if (link.startsWith("/")) {
      const [target, id] = link.split("#");
      const html = await exists(target!);
      if (!html) problems.push(`dead link: ${link}`);
      else if (id && !html.includes(`id="${id}"`)) problems.push(`nothing has the id in ${link}`);
    }
  }
  await page.close();
  return problems;
}
const seen = { title: new Map<string, string>(), description: new Map<string, string>() };

async function exists(target: string) {
  const file = path.extname(target) ? target : path.join(target, "index.html");
  return readFile(path.join("dist", file), "utf8").catch(() => null);
}

async function checkWeight(chrome: Chrome, route: string) {
  const { page, errors, loaded } = await visit(chrome, route, { width: 375 });
  let [raw, zipped, images] = [0, 0, 0];
  for (const { url, type } of loaded) {
    if (type !== "Script" && type !== "Image") continue;
    const body = await readFile(path.join("dist", decodeURIComponent(new URL(url).pathname)));
    if (type === "Image") images += body.length / 1000;
    else {
      raw += body.length / 1000;
      zipped += gzipSync(body).length / 1000;
    }
  }
  const fonts = loaded.filter(({ type }) => type === "Font").length;
  const shift = await page.evaluate<number>(`new Promise((resolve) => {
    let total = 0;
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) if (!entry.hadRecentInput) total += entry.value;
    }).observe({ type: "layout-shift", buffered: true });
    setTimeout(() => resolve(total), 200);
  })`);
  await page.close();
  const problems = [...errors];
  if (raw > MAX_SCRIPT_KB) problems.push(`${raw.toFixed(0)} KB of JavaScript`);
  if (fonts > MAX_FONTS) problems.push(`${fonts} font files`);
  if (shift > MAX_SHIFT) problems.push(`the layout moves while loading: ${shift.toFixed(3)}`);
  const facts = `${raw.toFixed(0)} KB JS (${zipped.toFixed(0)} zipped), ${images.toFixed(0)} KB images, shift ${shift.toFixed(3)}`;
  return { problems, facts };
}

async function checkAxe(chrome: Chrome, route: string) {
  const problems: string[] = [];
  for (const width of [375, 1440]) {
    const { page } = await visit(chrome, route, { width, still: true });
    await page.evaluate(`${axe}; true`);
    problems.push(
      ...(await page.evaluate<string[]>(`axe.run().then(({ violations }) =>
        violations.flatMap(({ id, help, nodes }) =>
          nodes.map(({ target }) => "${width} px: " + id + ", " + help + ": " + target.join(" "))))`)),
    );
    await page.close();
  }
  return problems;
}

/** The page has to be whole without JavaScript or motion. With the animations off it also holds still. */
async function checkStill(chrome: Chrome, route: string) {
  const states: Record<string, Options> = {
    "animations off": { width: 1440, still: true },
    "animations off, phone": { width: 375, still: true },
    "no JavaScript": { width: 1440, scripts: false },
    "no JavaScript, phone": { width: 375, scripts: false },
  };
  const problems: string[] = [];
  for (const [name, options] of Object.entries(states)) {
    const { page, errors } = await visit(chrome, route, options);
    const hidden = await page.evaluate<string[]>(`[
      ...document.querySelectorAll("main :is(h1, h2, h3, p, li, dt, dd, a, img)")]
      .filter((item) => {
        if (item.closest("[hidden], [popover], details, svg, ${SWAPS}")) return false;
        const { width, height } = item.getBoundingClientRect();
        return !item.checkVisibility({ opacityProperty: true, visibilityProperty: true }) ||
          width * height === 0;
      })
      .map((item) => item.outerHTML.slice(0, 90))`);
    const moving = !options.still ? [] : await page.evaluate<string[]>(`
      document.getAnimations().filter((item) => item.playState === "running").map(String)`);
    problems.push(
      ...hidden.map((item) => `${name}: hidden: ${item}`),
      ...moving.map((item) => `${name}: still moving: ${item}`),
      ...errors.map((error) => `${name}: ${error}`),
    );
    await page.close();
  }
  return problems;
}

async function press(page: Page, key: string, code: number, text?: string) {
  const event = { key, code: key, windowsVirtualKeyCode: code };
  await page.send("Input.dispatchKeyEvent", { type: text ? "keyDown" : "rawKeyDown", text, ...event });
  await page.send("Input.dispatchKeyEvent", { type: "keyUp", ...event });
  await sleep(90);
}

/** Presses Tab through the whole page and looks at every stop. Then opens the menu and the cards. */
async function checkKeyboard(chrome: Chrome, route: string) {
  const problems: string[] = [];
  for (const width of [375, 1440]) {
    const { page } = await visit(chrome, route, { width });
    const say = (text: string) => problems.push(`${width} px: ${text}`);
    const expected = await page.evaluate<string[]>(`[...document.querySelectorAll(
      "a[href], button, input, select, summary")].filter((item) => item.checkVisibility() &&
      !item.matches(":disabled, [tabindex='-1'], [type=radio]:not(:checked)")).map((item, i) => {
        item.dataset.stop = i;
        return item.textContent.trim().slice(0, 60) || item.name || item.outerHTML.slice(0, 60);
      })`);
    const reached = new Set<number>();
    for (let i = 0; i < expected.length + 5; i++) {
      await press(page, "Tab", 9);
      const stop = await page.evaluate<null | Record<"stop" | "height", number> & Record<"ring" | "clear", boolean>>(`(() => {
        const item = document.activeElement;
        if (item && item !== document.body && !item.dataset.stop) item.dataset.extra = "yes";
        if (!item?.dataset.stop) return null;
        const { outlineStyle, outlineWidth } = getComputedStyle(item);
        // A radio button is as big as its label.
        const target = item.type === "radio" ? item.closest("label") : item;
        const box = target.getBoundingClientRect();
        // A link in a sentence is as tall as its line, which WCAG allows.
        const inText = getComputedStyle(item).display === "inline" &&
          item.parentElement.textContent.trim() !== item.textContent.trim();
        const found = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
        return {
          stop: Number(item.dataset.stop),
          ring: outlineStyle !== "none" && parseFloat(outlineWidth) >= 2,
          clear: !!found && (target.contains(found) || found.contains(target)),
          height: inText ? 24 : box.height,
        };
      })()`);
      if (!stop || reached.has(stop.stop)) continue;
      reached.add(stop.stop);
      const name = expected[stop.stop];
      if (!stop.ring) say(`no focus ring: ${name}`);
      if (!stop.clear) say(`covered or off screen: ${name}`);
      if (stop.height < 24) say(`under 24 px tall: ${name}`);
    }
    const extra = await page.evaluate<number>("document.querySelectorAll('[data-extra]').length");
    if (extra) say(`${extra} tab stops that aren't links, buttons or fields`);
    for (const [i, name] of expected.entries()) if (!reached.has(i)) say(`Tab never reaches: ${name}`);

    const openers = await page.evaluate<string[]>(`[...new Set([...document.querySelectorAll(
      "button[popovertarget]:not([popovertargetaction])")].filter((item) => item.checkVisibility())
      .map((item) => item.getAttribute("popovertarget")))]`);
    for (const id of openers) {
      const open = `document.getElementById("${id}").matches(":popover-open")`;
      await page.evaluate(`[...document.querySelectorAll('button[popovertarget="${id}"]')]
        .find((item) => item.checkVisibility()).focus()`);
      await press(page, "Enter", 13, "\r");
      if (!(await page.evaluate<boolean>(open))) say(`Enter doesn't open ${id}`);
      await press(page, "Escape", 27);
      if (await page.evaluate<boolean>(open)) say(`Escape doesn't close ${id}`);
    }
    await page.close();
  }
  return problems;
}

/** A Give button opens Zeffy's form in a pop-up. Zeffy itself is blocked, so nothing is sent there. */
async function checkGiving(chrome: Chrome, route: string) {
  const problems: string[] = [];
  for (const width of [375, 1440]) {
    const { page } = await visit(chrome, route, { width });
    const say = (text: string) => problems.push(`${width} px: ${text}`);
    await page.send("Network.setBlockedURLs", { urls: ["*zeffy.com*"] });
    // Opening a church part's form closes its card, so there the focus goes back to what opened the card.
    const names = await page.evaluate<string[]>(`(() => {
      window.gifts = [...document.querySelectorAll("a[data-form]")].map((item) => {
        const card = item.closest("[popover]");
        return { item, card, from: card ? document.querySelector('[popovertarget="' + card.id + '"]') : item };
      });
      return gifts.map(({ item }) => item.textContent.trim());
    })()`);
    for (const [i, name] of names.entries()) {
      await page.evaluate(`gifts[${i}].card?.showPopover(); gifts[${i}].item.focus()`);
      await press(page, "Enter", 13, "\r");
      const opened = await page.evaluate<boolean>(`(() => {
        const dialog = document.querySelector(".give-form");
        const frames = [...dialog.querySelectorAll("iframe")].map(({ src }) => src);
        return dialog.open && dialog.contains(document.activeElement) &&
          frames.join() === gifts[${i}].item.dataset.form &&
          dialog.querySelector("h2").textContent === gifts[${i}].item.textContent.trim();
      })()`);
      if (!opened) say(`Enter doesn't open the form: ${name}`);
      await press(page, "Escape", 27);
      const back = await page.evaluate<boolean>(
        `!document.querySelector(".give-form").open && document.activeElement === gifts[${i}].from`,
      );
      if (!back) say(`Escape doesn't close the form and go back to its button: ${name}`);
    }
    await page.close();
  }
  return problems;
}

async function click(page: Page, selector: string) {
  const [x, y] = await page.evaluate<number[]>(`(() => {
    const item = document.querySelector(${JSON.stringify(selector)});
    item.scrollIntoView({ block: "center", behavior: "instant" });
    const box = item.getBoundingClientRect();
    return [box.x + box.width / 2, box.y + box.height / 2];
  })()`);
  const event = { x, y, button: "left", clickCount: 1 };
  await page.send("Input.dispatchMouseEvent", { type: "mousePressed", ...event });
  await page.send("Input.dispatchMouseEvent", { type: "mouseReleased", ...event });
  await sleep(120);
}

/** Every choice in a drop-down can be picked with the mouse. The list then closes and shows the pick. */
async function checkChoices(chrome: Chrome, route: string) {
  const problems: string[] = [];
  for (const width of [375, 1440]) {
    const { page } = await visit(chrome, route, { width, still: true });
    const lists = await page.evaluate<string[][]>(`[...document.querySelectorAll(".choice")].map((choice, i) => {
      choice.id = "choice-" + i;
      return [...choice.querySelectorAll("label")].map((item) => item.textContent.trim());
    })`);
    for (const [i, names] of lists.entries()) {
      // Backwards, because the first one is picked from the start.
      for (const [j, name] of [...names.entries()].reverse()) {
        await click(page, `#choice-${i} summary`);
        await click(page, `#choice-${i} label:nth-child(${j + 1})`);
        const picked = await page.evaluate<boolean>(`(() => {
          const choice = document.querySelector("#choice-${i}");
          return !choice.open && choice.querySelector(".value").textContent === ${JSON.stringify(name)} &&
            document.activeElement === choice.querySelector("summary");
        })()`);
        if (!picked) problems.push(`${width} px: a click doesn't pick ${name}`);
      }
    }
    await page.close();
  }
  return problems;
}

/** The bar leaves on the way down and is back after the first scroll up. */
async function checkHeader(chrome: Chrome, route: string) {
  const { page } = await visit(chrome, route, { width: 375 });
  const problems: string[] = [];
  const bottom = `Math.round(document.querySelector(".header").getBoundingClientRect().bottom)`;
  const steps: [by: number, shown: boolean][] = [[700, false], [-60, true], [400, false], [-2000, true]];
  for (const [by, shown] of steps) {
    await page.evaluate(`window.scrollBy({ top: ${by}, behavior: "instant" })`);
    await sleep(500);
    const edge = await page.evaluate<number>(bottom);
    if (edge > 0 !== shown) problems.push(`after scrolling ${by} px the bar is ${shown ? "gone" : "still there"}`);
  }
  await page.close();
  return problems;
}

async function shoot(chrome: Chrome, route: string) {
  for (const width of [375, 1440]) {
    const { page } = await visit(chrome, route, { width, still: true });
    await page.evaluate(`document.querySelectorAll("img").forEach((i) => (i.loading = "eager"))`);
    await page.evaluate(`Promise.all([...document.images].map((i) => i.decode().catch(() => {}))).then(() => true)`);
    const height = await page.evaluate<number>("document.documentElement.scrollHeight");
    const clip = { x: 0, y: 0, width, height, scale: 1 };
    const name = route === "/" ? "home" : route.slice(1).replace(".html", "").replaceAll("/", "-");
    const options = { format: "jpeg", quality: 82, captureBeyondViewport: true, clip };
    await writeFile(`${OUT}/${name}-${width}.jpg`, await page.shot(options));
    await page.close();
  }
}

if (shots) await mkdir(OUT, { recursive: true });
const queue = [...routes];
let failures = 0;

async function work() {
  const chrome = await launch();
  try {
    for (let route = queue.shift(); route; route = queue.shift()) {
      const weight = await checkWeight(chrome, route);
      const results: Problems = {
        layout: await checkLayout(chrome, route),
        basics: await checkBasics(chrome, route),
        weight: weight.problems,
        axe: await checkAxe(chrome, route),
        "without motion or JavaScript": await checkStill(chrome, route),
        keyboard: await checkKeyboard(chrome, route),
        giving: await checkGiving(chrome, route),
        choices: await checkChoices(chrome, route),
        header: await checkHeader(chrome, route),
      };
      if (shots) await shoot(chrome, route);
      const problems = Object.entries(results).flatMap(([check, list]) =>
        list.map((problem) => `    ${check}: ${problem}`),
      );
      failures += problems.length;
      console.log([`${problems.length ? "✗" : "✓"} ${route}  ${weight.facts}`, ...problems].join("\n"));
    }
  } finally {
    await chrome.close();
  }
}

try {
  await Promise.all(Array.from({ length: Math.min(BROWSERS, routes.length) }, work));
} finally {
  server.close();
}
if (shots) console.log(`\nPictures are in ${OUT}/`);
console.log(`\n${routes.length} pages, ${failures} ${failures === 1 ? "problem" : "problems"}`);
if (failures) process.exit(1);
