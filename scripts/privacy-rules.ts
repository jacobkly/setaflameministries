/** The privacy rules, kept free of process exits so the tests can call them. */
import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import sharp from "sharp";

const IMAGE = /\.(jpe?g|png|webp|avif|gif|tiff?)$/i;
const UNREADABLE_IMAGE = /\.(heic|heif|raw|cr2|nef|dng)$/i;
const VIDEO = /\.(mp4|m4v|mov|webm)$/i;
const TEXT = /\.(html|css|js|json|xml|txt|svg|md|webmanifest)$/i;

/** Atoms and keys that phones use to store where a clip was filmed. */
const VIDEO_LOCATION_MARKS = ["©xyz", "loci", "com.apple.quicktime.location"];
const INLINE_IMAGE = /data:image\/(jpe?g|png|webp|avif|gif|heic)/i;

export interface MediaEntry {
  file: string;
  origin: string;
  privacyReviewedBy?: string;
  reviewedAt?: string;
}

export interface Place {
  name: string;
  pattern: RegExp;
}

export async function listFiles(dir: string): Promise<string[]> {
  const entries = await readdir(dir, { recursive: true, withFileTypes: true });
  return entries
    .filter((entry) => entry.isFile())
    .map((entry) => path.join(entry.parentPath, entry.name));
}

const escape = (value: string) => value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

export function buildPlaces(lists: Record<string, unknown>): Place[] {
  const names = Object.values(lists).flatMap((list) => (Array.isArray(list) ? list : []));
  const places = names.map((name: string) => ({
    name,
    // "_" and "-" also separate words, so file names like goa_trip.jpg match.
    pattern: new RegExp(`(?<![\\p{L}\\p{N}])${escape(name).replace(/ /g, "[ _-]+")}(?![\\p{L}\\p{N}])`, "iu"),
  }));
  places.push({
    name: "a region inside a country (the site names countries only)",
    pattern:
      /\b(north|south|east|west|central)(ern|[ -]?east(ern)?|[ -]?west(ern)?)?[ _-]+(pakistan|india|nepal|bhutan)\b/iu,
  });
  return places;
}

export const findPlaces = (text: string, places: Place[]) =>
  places.filter(({ pattern }) => pattern.test(text)).map(({ name }) => name);

export async function findImageMetadata(file: string): Promise<string[]> {
  const meta = await sharp(file).metadata();
  return (["exif", "xmp", "iptc", "tifftagPhotoshop"] as const).filter((key) => meta[key]);
}

export const hasVideoLocation = (bytes: Buffer) =>
  VIDEO_LOCATION_MARKS.some((mark) => bytes.includes(Buffer.from(mark, "latin1")));

/** A field image is ready once a person has checked it. A TODO means it still waits. */
const reviewed = ({ privacyReviewedBy, reviewedAt }: MediaEntry) =>
  [privacyReviewedBy, reviewedAt].every((value) => value && !value.startsWith("TODO"));

/** The field photos nobody has checked yet. The build names them, and only the launch check fails on them. */
export const findUnreviewed = (media: Record<string, MediaEntry>) =>
  Object.keys(media).filter((id) => media[id]!.origin === "field" && !reviewed(media[id]!));

/** The logo as home screen icons, made by scripts/icons.ts. Only these need no entry in media.json. */
const ICONS = new Set(["apple-touch-icon.png", "icon-192.png", "icon-512.png"]);

/** Astro names a built file "name.hash.webp", so the first part is the source name. */
const stem = (file: string) => path.basename(file).split(".")[0];

export async function checkPrivacy(options: {
  builtDir: string;
  contentDir: string;
  /** The pictures in the repo. Each one has to be on a page: the rest stay in docs/, out of git. */
  assetsDir?: string;
  media: Record<string, MediaEntry>;
  places: Place[];
}): Promise<string[]> {
  const { builtDir, contentDir, assetsDir, media, places } = options;
  const problems: string[] = [];
  const listed = new Set(Object.values(media).map((entry) => stem(entry.file)));
  const built = new Set<string>();

  for (const root of [contentDir, builtDir]) {
    for (const file of await listFiles(root)) {
      const relative = path.relative(root, file);
      const label = `${path.basename(root)}/${relative.replaceAll("\\", "/")}`;

      for (const name of findPlaces(relative, places)) {
        problems.push(`${label}: the file name contains a blocked place: ${name}`);
      }
      if (TEXT.test(file)) {
        const text = await readFile(file, "utf8");
        for (const name of findPlaces(text, places)) {
          problems.push(`${label}: contains a blocked place: ${name}`);
        }
        if (INLINE_IMAGE.test(text)) {
          problems.push(`${label}: holds an inline image, which skips the media review`);
        }
      }
      if (root !== builtDir) continue;

      if (UNREADABLE_IMAGE.test(file)) {
        problems.push(`${label}: this image format can't be checked, so convert it first`);
      }
      if (IMAGE.test(file)) {
        const found = await findImageMetadata(file);
        if (found.length > 0) problems.push(`${label}: still holds ${found.join(", ")} metadata`);
      }
      if (VIDEO.test(file) && hasVideoLocation(await readFile(file))) {
        problems.push(`${label}: still holds location data`);
      }
      if (IMAGE.test(file) || VIDEO.test(file)) {
        built.add(stem(file));
        if (!listed.has(stem(file)) && !ICONS.has(relative)) problems.push(`${label}: has no entry in media.json`);
      }
    }
  }

  if (assetsDir) {
    for (const file of await listFiles(assetsDir)) {
      if ((IMAGE.test(file) || VIDEO.test(file)) && !built.has(stem(file))) {
        const label = `${path.basename(assetsDir)}/${path.relative(assetsDir, file).replaceAll("\\", "/")}`;
        problems.push(`${label}: no page shows it, so keep it in docs/ instead of the repo`);
      }
    }
  }
  return problems;
}
