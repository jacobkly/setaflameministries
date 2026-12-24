/** Reads the content files and turns them into words for the pages. */
import { getCollection, getEntry, type CollectionEntry } from "astro:content";

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});
const conjunction = new Intl.ListFormat("en-GB", { type: "conjunction" });
const longDate = new Intl.DateTimeFormat("en-US", { dateStyle: "long", timeZone: "UTC" });

export const usd = (amount: number) => money.format(amount);
/** Titles are sized so their longest word fits the line. */
export const longestWord = (text: string) => Math.max(...text.split(" ").map((word) => word.length));
/** How wide the title font sets a text, in em. Four sizes of letters are close enough. */
const inkWidth = (text: string) =>
  [...text].reduce((sum, letter) => {
    if (/[mwMW]/.test(letter)) return sum + 0.75;
    if (/[frtzEFLTZ]/.test(letter)) return sum + 0.35;
    return sum + (/[ijlI1 .,:!'’]/.test(letter) ? 0.22 : 0.45);
  }, 0);
/** The longest line of a title on a few even lines, in em. Divide a width by it to fill that width. */
export function titleWidth(title: string, most = 3) {
  const words = title.split(" ");
  const fits = (limit: number) => {
    let [lines, line] = [1, ""];
    for (const word of words) {
      const longer = line ? `${line} ${word}` : word;
      if (inkWidth(longer) > limit) [lines, line] = [lines + 1, word];
      else line = longer;
    }
    return lines <= most && words.every((word) => inkWidth(word) <= limit);
  };
  const parts = words.flatMap((_, from) => words.slice(from).map((_, count) => words.slice(from, from + count + 1).join(" ")));
  /* A short title doesn't grow past what 3.5 em gives it. */
  return parts.map(inkWidth).sort((a, b) => a - b).find((width) => width >= 3.5 && fits(width)) ?? 3.5;
}
export const list = (items: string[]) => conjunction.format(items);
export const date = (iso: string) => longDate.format(new Date(iso));
export const isTodo = (value: string) => value.startsWith("TODO: ");
/** A link target, or nothing while the content file still says TODO. */
export const known = (value: string) => (isTodo(value) ? undefined : value);

/** Splits "What we know. TODO: what we don't" so the page can show the two parts differently. */
export function splitTodo(value: string): { text: string; todo?: string } {
  const [text, todo] = value.split(/\s*TODO: /);
  return { text, todo };
}

const byOrder = <T extends { data: { order: number } }>(a: T, b: T) => a.data.order - b.data.order;

export const settings = (await getEntry("settings", "site"))!.data;
export const ministries = (await getCollection("ministries")).sort(byOrder);
export const leaders = (await getCollection("leaders")).sort(byOrder);
/** The newest first. Stories from the same day go by file name. */
export const stories = (await getCollection("stories")).sort(
  (a, b) => b.data.publishedAt.localeCompare(a.data.publishedAt) || a.id.localeCompare(b.id),
);
export const pastors = await getCollection("pastors");

const COUNTRY_ORDER = ["pakistan", "india", "nepal", "bhutan"];
export const countries = (await getCollection("countries", ({ data }) => data.enabled)).sort(
  (a, b) => COUNTRY_ORDER.indexOf(a.id) - COUNTRY_ORDER.indexOf(b.id),
);
export const countryName = (id: string) =>
  countries.find((country) => country.id === id)?.data.name ?? id;
export const countryNames = list(countries.map(({ data }) => data.name));
export function ministry(id: string) {
  const found = ministries.find((item) => item.id === id);
  if (!found) throw new Error(`There is no ministry called ${id}`);
  return found;
}
export const ministryName = (id: string) => ministry(id).data.name;

/** One line per price, such as "$100 a month in Pakistan". A gift with no set price has none. */
export function prices({ data }: CollectionEntry<"ministries">): string[] {
  const { amountUsd, rangeUsd, options, monthly } = data.givingUnit;
  const every = monthly ? " a month" : "";
  if (rangeUsd) return [`${usd(rangeUsd[0])} to ${usd(rangeUsd[1])}${every}`];
  if (options) {
    return options.map(
      (option) => `${usd(option.amountUsd)}${every} in ${list(option.countries.map(countryName))}`,
    );
  }
  return amountUsd ? [`${usd(amountUsd)}${every}`] : [];
}

/** A number with everything the page has to say about it. */
export async function getStat(id: string) {
  const { data } = (await getEntry("stats", id))!;
  const number = `${data.prefix ?? ""}${data.value.toLocaleString("en-US")}${data.suffix ?? ""}`;
  const source = data.sample ? undefined : splitTodo(data.source).text.replace(/\.$/, "");
  return { id, number, ...data, source, asOf: asOf(data.asOf) };
}

function asOf(value: string) {
  if (isTodo(value)) return "date still to add";
  return value.length === 4 ? `as of ${value}` : `as of ${date(value)}`;
}

const components = await getCollection("buildingComponents");
/** The parts of a church of one size, in the order they are built. */
export const tierParts = (tier: number) =>
  components
    .filter(({ data }) => data.tier === tier)
    .map(({ data: { svgLayerId, constructionOrder, ...part } }) => ({ ...part, layer: svgLayerId, order: constructionOrder }))
    .sort((a, b) => a.order - b.order);
