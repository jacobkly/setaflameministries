import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://www.setaflameministries.org",
  output: "static",
  trailingSlash: "ignore",
  build: { format: "directory" },
  devToolbar: { enabled: false },
});
