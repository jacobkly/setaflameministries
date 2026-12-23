import { defineCollection } from "astro:content";
import { file, glob } from "astro/loaders";
import * as schemas from "./content/schemas.ts";

const json = (name: string) => file(`src/content/${name}.json`);
/** A file that starts with _ is a template and never shows. */
const markdown = (name: string) => glob({ base: `./src/content/${name}`, pattern: "**/[^_]*.md" });

export const collections = {
  ministries: defineCollection({ loader: markdown("ministries"), schema: schemas.ministry }),
  stories: defineCollection({ loader: markdown("stories"), schema: schemas.story }),
  leaders: defineCollection({ loader: markdown("leaders"), schema: schemas.leader }),
  stats: defineCollection({ loader: json("stats"), schema: schemas.stat }),
  buildingComponents: defineCollection({
    loader: json("buildingComponents"),
    schema: schemas.buildingComponent,
  }),
  pastors: defineCollection({ loader: json("pastors"), schema: schemas.pastor }),
  countries: defineCollection({ loader: json("countries"), schema: schemas.countryEntry }),
  media: defineCollection({ loader: json("media"), schema: schemas.media }),
  settings: defineCollection({ loader: json("settings"), schema: schemas.settings }),
};
