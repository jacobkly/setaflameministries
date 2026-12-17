import sitemap from "@astrojs/sitemap";
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://www.setaflameministries.org",
  output: "static",
  trailingSlash: "ignore",
  // A page's styles are a few small files. In the page itself they don't hold up the first paint.
  build: { format: "directory", inlineStylesheets: "always" },
  integrations: [sitemap({ filter: (page) => !page.includes("/newsletter/thanks") })],
  devToolbar: { enabled: false },
  // Inlined images would skip the media review in scripts/check-privacy.ts.
  vite: { build: { assetsInlineLimit: 0 } },
});
