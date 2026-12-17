/** Serves dist/ and drives the installed Chrome over its debugging protocol. No extra packages. */
import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import path from "node:path";

const CHROME = [
  process.env.CHROME_PATH,
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/usr/bin/google-chrome",
].find((file) => file && existsSync(file));

const TYPES: Record<string, string> = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css",
  ".js": "text/javascript",
  ".webp": "image/webp",
  ".avif": "image/avif",
  ".jpg": "image/jpeg",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
  ".xml": "text/xml",
};

export const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export async function serve(root: string) {
  const server = createServer(async (request, response) => {
    let file = path.join(root, decodeURIComponent(new URL(request.url!, "http://x").pathname));
    if (!path.extname(file)) file = path.join(file, "index.html");
    try {
      const body = await readFile(file);
      const type = TYPES[path.extname(file)] ?? "application/octet-stream";
      const range = /bytes=(\d+)-(\d*)/.exec(request.headers.range ?? "");
      if (range) {
        const start = Number(range[1]);
        const end = range[2] ? Number(range[2]) : body.length - 1;
        response.writeHead(206, {
          "content-type": type,
          "content-range": `bytes ${start}-${end}/${body.length}`,
          "accept-ranges": "bytes",
        });
        response.end(body.subarray(start, end + 1));
      } else {
        response.writeHead(200, { "content-type": type, "accept-ranges": "bytes" });
        response.end(body);
      }
    } catch {
      response.writeHead(404);
      response.end();
    }
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address() as { port: number };
  return { url: `http://127.0.0.1:${port}`, close: () => server.close() };
}

type Params = Record<string, unknown>;

export interface Page {
  send: (method: string, params?: Params) => Promise<any>;
  on: (method: string, listener: (params: any) => void) => void;
  evaluate: <T>(expression: string) => Promise<T>;
  open: (url: string) => Promise<void>;
  size: (width: number, height: number) => Promise<void>;
  shot: (options?: Params) => Promise<Buffer>;
  close: () => Promise<void>;
}

export async function launch() {
  if (!CHROME) throw new Error("Chrome not found. Set CHROME_PATH to its program file");
  const profile = await mkdtemp(path.join(tmpdir(), "site-chrome-"));
  const chrome = spawn(
    CHROME,
    [
      "--headless=new",
      "--remote-debugging-port=0",
      `--user-data-dir=${profile}`,
      "--no-first-run",
      "--hide-scrollbars",
      "--autoplay-policy=no-user-gesture-required",
      "about:blank",
    ],
    { stdio: ["ignore", "ignore", "pipe"] },
  );
  const endpoint = await new Promise<string>((resolve, reject) => {
    let output = "";
    chrome.stderr!.on("data", (chunk) => {
      output += chunk;
      const match = /ws:\/\/\S+/.exec(output);
      if (match) resolve(match[0]);
    });
    chrome.on("exit", () => reject(new Error(`Chrome stopped: ${output}`)));
  });

  const socket = new WebSocket(endpoint);
  await new Promise((resolve) => socket.addEventListener("open", resolve, { once: true }));
  let lastId = 0;
  const waiting = new Map<number, { resolve: (v: any) => void; reject: (e: Error) => void }>();
  const listeners = new Map<string, ((params: any) => void)[]>();
  socket.addEventListener("message", ({ data }) => {
    const message = JSON.parse(String(data));
    if (message.id) {
      const call = waiting.get(message.id);
      waiting.delete(message.id);
      if (message.error) call?.reject(new Error(message.error.message));
      else call?.resolve(message.result);
    } else {
      for (const listener of listeners.get(`${message.sessionId}:${message.method}`) ?? []) {
        listener(message.params);
      }
    }
  });
  const call = (method: string, params: Params = {}, sessionId?: string) =>
    new Promise<any>((resolve, reject) => {
      waiting.set(++lastId, { resolve, reject });
      socket.send(JSON.stringify({ id: lastId, method, params, sessionId }));
    });

  async function newPage(): Promise<Page> {
    const { targetId } = await call("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await call("Target.attachToTarget", { targetId, flatten: true });
    const page: Page = {
      send: (method, params) => call(method, params, sessionId),
      on: (method, listener) => {
        const key = `${sessionId}:${method}`;
        listeners.set(key, [...(listeners.get(key) ?? []), listener]);
      },
      async evaluate(expression) {
        const { result, exceptionDetails } = await page.send("Runtime.evaluate", {
          expression,
          awaitPromise: true,
          returnByValue: true,
        });
        if (exceptionDetails) {
          throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text);
        }
        return result.value;
      },
      async open(url) {
        const loaded = new Promise<void>((resolve) => page.on("Page.loadEventFired", () => resolve()));
        await page.send("Page.navigate", { url });
        await loaded;
      },
      async size(width, height) {
        await page.send("Emulation.setDeviceMetricsOverride", {
          width,
          height,
          deviceScaleFactor: 1,
          mobile: width < 768,
        });
      },
      async shot(options = {}) {
        const { data } = await page.send("Page.captureScreenshot", { format: "png", ...options });
        return Buffer.from(data, "base64");
      },
      close: () => call("Target.closeTarget", { targetId }),
    };
    await page.send("Page.enable");
    await page.send("Runtime.enable");
    return page;
  }

  return {
    newPage,
    async close() {
      const stopped = new Promise((resolve) => chrome.once("exit", resolve));
      await call("Browser.close").catch(() => {});
      await stopped;
      await rm(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
    },
  };
}
