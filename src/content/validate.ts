import { getCollection } from "astro:content";
import { findProblems, type Collections } from "./integrity.ts";

async function validate() {
  const collections: Collections = {
    ministries: await getCollection("ministries"),
    stories: await getCollection("stories"),
    leaders: await getCollection("leaders"),
    stats: await getCollection("stats"),
    churchProjects: await getCollection("churchProjects"),
    buildingComponents: await getCollection("buildingComponents"),
    pastors: await getCollection("pastors"),
    countries: await getCollection("countries"),
    media: await getCollection("media"),
    settings: await getCollection("settings"),
  };
  const problems = findProblems(collections);
  if (problems.length > 0) {
    throw new Error(`Content problems:\n- ${problems.join("\n- ")}`);
  }
}

/** The base layout awaits this, so no page builds on broken content. */
export const contentChecked = validate();
