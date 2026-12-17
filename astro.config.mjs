import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://www.setaflameministries.org",
  output: "static",
  trailingSlash: "ignore",
  build: { format: "directory" },
  devToolbar: { enabled: false },
  // Inlined images would skip the media review in scripts/check-privacy.ts.
  vite: { build: { assetsInlineLimit: 0 } },
});
