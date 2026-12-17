/** Finds a lab image and its media entry by id, so no image is used without a review entry. */
import { getEntry } from "astro:content";
import type { ImageMetadata } from "astro";

const files = import.meta.glob<{ default: ImageMetadata }>("../assets/lab/*.webp", { eager: true });

export async function art(id: string) {
  const file = files[`../assets/lab/${id}.webp`];
  const entry = await getEntry("media", id);
  if (!file || !entry) throw new Error(`Lab image ${id} needs a file and an entry in media.json`);
  return { src: file.default, alt: entry.data.alt, caption: entry.data.caption };
}
