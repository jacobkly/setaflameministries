/** Finds a picture and its media entry by id, so no picture is used without a review entry. */
import { getEntry } from "astro:content";
import type { ImageMetadata } from "astro";

const files = import.meta.glob<ImageMetadata>("../assets/{prints,portraits}/*.webp", {
  eager: true,
  import: "default",
});
const pictures = new Map(
  Object.entries(files).map(([path, file]) => [path.slice(path.lastIndexOf("/") + 1, -5), file]),
);

/** Where the light is in each print, in percent. The orange ink spreads from there. */
const LIGHTS: Record<string, [number, number]> = {
  "night-wide": [70, 60],
  "night-tall": [51, 67],
  flame: [51, 80],
  kiln: [40, 71],
  road: [72, 52],
  church: [41, 68],
  "wall-wide": [65, 60],
  "wall-tall": [50, 70],
  "wall-open-wide": [65, 60],
  "wall-open-tall": [50, 70],
  table: [50, 58],
  gathering: [50, 58],
  meal: [50, 75],
  prayer: [42, 62],
  sending: [24, 70],
  letter: [50, 53],
  lamp: [66, 67],
  door: [71, 54],
  book: [63, 64],
  hill: [50, 47],
  pakistan: [66, 47],
  india: [42, 33],
  nepal: [31, 40],
  bhutan: [56, 33],
  "pastor-1": [68, 33],
  "pastor-2": [30, 39],
  "pastor-3": [63, 21],
};

/** Any picture: a print or a portrait. */
export async function picture(id: string) {
  const src = pictures.get(id);
  const entry = await getEntry("media", id);
  if (!src || !entry) throw new Error(`Picture ${id} needs a file and an entry in media.json`);
  return { src, alt: entry.data.alt, caption: entry.data.caption };
}

/** A print, with its light. */
export async function art(id: string) {
  const light = LIGHTS[id];
  if (!light) throw new Error(`Print ${id} needs a light in art.ts`);
  return { ...(await picture(id)), light };
}
