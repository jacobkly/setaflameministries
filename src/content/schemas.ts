import { z } from "astro/zod";

/**
 * Schemas for every content collection. They live apart from content.config.ts
 * so the tests can import them without Astro's virtual modules.
 *
 * Unknown facts are written as "TODO: what is missing and who has it". A TODO is
 * allowed while we build and is shown on the page. `npm run check:launch` fails
 * while any are left. A missing or empty field always fails the build.
 *
 * Made-up numbers carry `sample: true`. The page labels them, and the launch check fails on them too.
 */

export const TODO_PATTERN = /^TODO: \S/;
export const isTodo = (value: unknown): value is string =>
  typeof value === "string" && TODO_PATTERN.test(value);

const todo = z.string().regex(TODO_PATTERN, {
  error: 'Write unknown facts as "TODO: what is missing"',
});
const text = z.string().trim().min(1, { error: "Must not be empty" });
/** YAML turns an unquoted 2026-12-16 into a Date, so turn it back first. */
const isoDate = z.preprocess(
  (value) => (value instanceof Date ? value.toISOString().slice(0, 10) : value),
  z.iso.date({ error: "Use a date like 2026-12-16" }),
);
/** Some sources only give a year. */
const year = z.string().regex(/^20\d{2}$/);
const orTodo = <T extends z.ZodType>(schema: T) => z.union([todo, schema]);

const httpsUrl = z
  .url()
  .refine((url) => url.startsWith("https://"), { error: "Must start with https://" });
const zeffyFormUrl = httpsUrl.refine(
  (url) => new URL(url).hostname === "www.zeffy.com",
  { error: "Must be a www.zeffy.com form" },
);
const id = z
  .string()
  .regex(/^[a-z0-9]+(-[a-z0-9]+)*$/, { error: "Use lowercase words joined by hyphens" });
const usd = z.number().positive();
const sample = z.boolean().default(false);

const maxWords = (limit: number) => (value: string) =>
  value.trim().split(/\s+/).length <= limit;

export const privacyLevel = z.enum(["public", "name-changed", "anonymous"], {
  error: "Set a privacyLevel: public, name-changed or anonymous",
});
/** A portrait is a photo of a leader from the old website, engraved by scripts/art/portraits.py. */
export const mediaOrigin = z.enum(["field", "us-shoot", "portrait", "illustration", "ai-illustration"]);
export const tier = z.union([z.literal(2000), z.literal(10000)]);

/** The only countries the site names. Nothing below country level, ever. */
export const country = z.enum(["pakistan", "india", "nepal", "bhutan"]);

export const stat = z.strictObject({
  label: text,
  value: z.number().nonnegative(),
  prefix: z.string().optional(),
  suffix: z.string().optional(),
  source: text,
  sourceUrl: httpsUrl.optional(),
  asOf: orTodo(z.union([year, isoDate])),
  ministry: id.optional(),
  sample,
});

/** A gift with no price takes any amount. */
export const givingUnit = z
  .strictObject({
    label: text,
    amountUsd: usd.optional(),
    rangeUsd: z.tuple([usd, usd]).optional(),
    /** Fixed prices that differ by country, such as pastor sponsorship. */
    options: z
      .array(z.strictObject({ amountUsd: usd, countries: z.array(country).min(1) }))
      .min(1)
      .optional(),
    monthly: z.boolean().default(false),
  })
  .refine(
    (unit) =>
      [unit.amountUsd, unit.rangeUsd, unit.options].filter((price) => price !== undefined)
        .length <= 1,
    { error: "Set only one of amountUsd, rangeUsd or options" },
  )
  .refine((unit) => !unit.rangeUsd || unit.rangeUsd[0] < unit.rangeUsd[1], {
    error: "rangeUsd goes from low to high",
  });

export const ministry = z.strictObject({
  name: text,
  tagline: text,
  order: z.number().int().positive(),
  /** The three main ministries get a chapter on the home page. */
  flagship: z.boolean(),
  printId: id,
  givingUnit,
  zeffyFormUrl: orTodo(zeffyFormUrl),
  /** Big chapters that tell the problem over time. Freedom uses them. */
  chapters: z.array(z.strictObject({ title: text, body: text })).optional(),
  stages: z.array(z.strictObject({ title: text, body: text })),
  faq: z.array(z.strictObject({ q: text, a: text })),
  statIds: z.array(id),
  featuredStory: id.optional(),
  prayer: z.array(text).min(1),
});

export const buildingComponent = z.strictObject({
  tier,
  name: text,
  what: text,
  why: text,
  priceUsd: usd,
  constructionOrder: z.number().int().positive(),
  svgLayerId: id,
  hotspot3d: z.strictObject({ position: text, normal: text }).optional(),
  sample,
});

export const churchProject = z.strictObject({
  displayName: text,
  country,
  believers: z.number().int().positive(),
  tier,
  goalUsd: usd,
  zeffyCampaignId: text,
  zeffyFormUrl: orTodo(zeffyFormUrl),
  componentOverrides: z
    .array(
      z.strictObject({
        componentId: id,
        priceUsd: usd.optional(),
        zeffyFormUrl: zeffyFormUrl.optional(),
      }),
    )
    .optional(),
  status: z.enum(["waiting", "funding", "building", "complete"]),
  /** Always filled in, so a missing total can never show up as $0. */
  amountRaisedAtBuildUsd: z.number().nonnegative(),
  mediaIds: z.array(id),
  updates: z.array(z.strictObject({ date: isoDate, body: text })),
  sample,
});

export const story = z
  .strictObject({
    title: text,
    ministry: id,
    country,
    privacyLevel,
    displayName: text.optional(),
    contentNote: z.boolean(),
    publishedAt: isoDate,
    mediaIds: z.array(id),
    /** Lorem ipsum that holds a layout open. Never shown as a real story. */
    placeholder: z.boolean().default(false),
  })
  .refine((entry) => entry.privacyLevel !== "anonymous" || !entry.displayName, {
    error: "An anonymous story can't have a displayName",
  });

export const pastor = z.strictObject({
  /** Always a changed name, never the real one. */
  displayName: text,
  country,
  since: text.optional(),
  line: text,
  illustrationId: id,
  monthlyUsd: z.union([z.literal(100), z.literal(150)]),
  sample,
});

export const countryEntry = z.strictObject({
  name: text,
  enabled: z.boolean(),
  wwlRank: z.number().int().min(1).max(50).optional(),
  wwlYear: z.number().int().min(2026).optional(),
  summary: text,
  workLine: text,
  statIds: z.array(id),
  /** How many pastors and evangelists are supported here. */
  pastorStatId: id,
  heroMediaId: id,
  prayer: z.array(text).min(1),
});

export const leader = z.strictObject({
  name: text,
  role: text,
  church: text,
  /** Mark, Jacob and Nazar, confirmed 2026-12-16. */
  core: z.boolean(),
  board: z.boolean(),
  bioShort: text.refine(maxWords(80), { error: "bioShort is 80 words or fewer" }),
  portraitId: orTodo(id),
  order: z.number().int().positive(),
  /** Where the facts came from, and anything still unconfirmed. */
  source: text,
  note: text.optional(),
});

export const media = z
  .strictObject({
    file: text,
    alt: text,
    origin: mediaOrigin,
    caption: text.optional(),
    privacyLevel,
    consent: z.boolean(),
    privacyReviewedBy: text.optional(),
    reviewedAt: isoDate.optional(),
  })
  .refine((item) => item.origin !== "field" || item.privacyReviewedBy, {
    path: ["privacyReviewedBy"],
    error: "A field image needs privacyReviewedBy before it can be published",
  })
  .refine((item) => item.origin !== "field" || item.reviewedAt, {
    path: ["reviewedAt"],
    error: "A field image needs reviewedAt before it can be published",
  })
  .refine((item) => item.privacyLevel === "anonymous" || item.consent, {
    path: ["consent"],
    error: "Only anonymous media can be published without consent",
  })
  .refine(
    (item) => item.origin !== "ai-illustration" || item.caption?.includes("Illustration"),
    { path: ["caption"], error: 'An ai-illustration caption must include "Illustration"' },
  );

export const settings = z.strictObject({
  legalName: text,
  ein: orTodo(z.string().regex(/^\d{2}-\d{7}$/, { error: "Use the form 12-3456789" })),
  nonprofitStatement: text,
  email: z.email(),
  instagramUrl: httpsUrl,
  generalFundUrl: zeffyFormUrl,
  mailchimpActionUrl: orTodo(httpsUrl),
});
