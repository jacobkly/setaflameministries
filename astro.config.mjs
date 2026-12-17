import sitemap from "@astrojs/sitemap";
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://www.setaflameministries.org",
  output: "static",
  trailingSlash: "ignore",
  // A page's styles are a few small files. In the page itself they don't hold up the first paint.
  build: { format: "directory", inlineStylesheets: "always" },
  // The page behind a link is fetched as soon as the link is on screen, so it opens at once.
  prefetch: { prefetchAll: true, defaultStrategy: "viewport" },
  integrations: [sitemap({ filter: (page) => !page.includes("/newsletter/thanks") })],
  devToolbar: { enabled: false },
  vite: {
    // Inlined images would skip the media review in scripts/check-privacy.ts.
    build: { assetsInlineLimit: 0 },
    // `npm run preview` only serves the finished files, so a tunnel with any address may show it.
    preview: { allowedHosts: true },
  },
});
