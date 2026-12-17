/** The words on the lab home pages. All three styles read from here, so only the look differs. */
import { getCollection, getEntry, type CollectionEntry } from "astro:content";

const usd = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});
const list = new Intl.ListFormat("en-GB", { type: "conjunction" });
const isTodo = (value: string) => value.startsWith("TODO: ");
const firstParagraph = (body = "") => body.trim().split(/\r?\n\r?\n/)[0];

const countries = await Promise.all(
  (["pakistan", "india", "nepal", "bhutan"] as const).map(async (id) => {
    const { data } = (await getEntry("countries", id))!;
    return { id, name: data.name, rank: data.wwlRank, work: data.workLine };
  }),
);
const countryName = (id: string) => countries.find((country) => country.id === id)!.name;
const countryNames = list.format(countries.map((country) => country.name));

/** One line per price, such as "$100 a month in Pakistan". */
function prices({ data }: CollectionEntry<"ministries">): string[] {
  const { amountUsd, rangeUsd, options, monthly } = data.givingUnit;
  const every = monthly ? " a month" : "";
  if (rangeUsd) return [`${usd.format(rangeUsd[0])} to ${usd.format(rangeUsd[1])}${every}`];
  if (options) {
    return options.map(
      (option) =>
        `${usd.format(option.amountUsd)}${every} in ${list.format(option.countries.map(countryName))}`,
    );
  }
  return [`${usd.format(amountUsd!)}${every}`];
}

const ministries = (await getCollection("ministries"))
  .sort((a, b) => a.data.order - b.data.order)
  .map((entry) => ({
    id: entry.id,
    name: entry.data.name,
    tagline: entry.data.tagline,
    body: firstParagraph(entry.body),
    unit: entry.data.givingUnit.label,
    prices: prices(entry),
    formUrl: isTodo(entry.data.zeffyFormUrl) ? undefined : entry.data.zeffyFormUrl,
    todo: isTodo(entry.data.zeffyFormUrl) ? entry.data.zeffyFormUrl : undefined,
  }));

async function stat(id: string) {
  const { data } = (await getEntry("stats", id))!;
  return {
    id,
    label: data.label,
    value: data.value,
    number: `${data.value.toLocaleString("en-US")}${data.suffix ?? ""}`,
    note: `Source: ${data.source}. As of: ${data.asOf}.`,
  };
}

const story = (await getEntry("stories", "placeholder"))!;
const settings = (await getEntry("settings", "site"))!.data;

export const copy = {
  opening: {
    title: "Setting a flame in the darkest of places",
    lede: `We free families held by debt, stand with local pastors and build churches. We work in ${countryNames}.`,
    link: "See what a gift does",
  },
  story: {
    title: story.data.title,
    paragraphs: story.body!.trim().split(/\r?\n\r?\n/),
    flag: "Placeholder story. A real one goes here once there is consent to share it.",
  },
  work: {
    title: "The fire spreads",
    lede: "Every gift does one clear thing.",
    ministries,
  },
  where: {
    title: "Where we serve",
    lede: "All four countries are on the 2026 World Watch List, which ranks the 50 places where it is hardest to follow Jesus.",
    source: "Source: Open Doors, World Watch List 2026. TODO: the lit map replaces this list in M4.",
    countries,
  },
  proof: {
    title: "What has happened so far",
    stats: await Promise.all(
      ["people-reached", "salvations", "freed-from-slavery", "church-plants"].map(stat),
    ),
    need: await stat("unreached-share"),
  },
  part: {
    title: "Your part",
    give: {
      title: "Give",
      body: "Free a family, stand with a pastor or help build a church.",
      link: "Give now",
      href: settings.generalFundUrl,
    },
    pray: {
      title: "Pray",
      body: `Pray for ${countryNames}, and for the pastors who live there.`,
      link: "See the four countries",
      href: "#where",
    },
    go: {
      title: "Go",
      body: "Join a trip, volunteer or host a fundraiser.",
      link: "Write to us",
      href: `mailto:${settings.email}`,
    },
  },
  settings,
};
