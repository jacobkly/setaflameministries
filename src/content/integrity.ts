/**
 * Checks that need more than one entry at a time: references that point nowhere
 * and values that must be unique. Pure functions, so the tests can call them.
 */

export interface Entry {
  id: string;
  data: Record<string, any>;
}
export type Collections = Record<string, Entry[]>;

interface Reference {
  from: string;
  to: string;
  read: (data: Record<string, any>) => (string | undefined)[];
}

/** The parts of one church, in the order they are built, with that project's own prices. */
export function projectParts(project: Record<string, any>, components: Entry[]) {
  const overrides: { componentId: string; priceUsd?: number; zeffyFormUrl?: string }[] =
    project.componentOverrides ?? [];
  return components
    .filter(({ data }) => data.tier === project.tier)
    .map(({ id, data }) => {
      const own = overrides.find(({ componentId }) => componentId === id);
      return {
        id,
        name: data.name as string,
        what: data.what as string,
        why: data.why as string,
        layer: data.svgLayerId as string,
        order: data.constructionOrder as number,
        priceUsd: (own?.priceUsd ?? data.priceUsd) as number,
        formUrl: own?.zeffyFormUrl,
      };
    })
    .sort((a, b) => a.order - b.order);
}

const isTodo = (value: string) => value.startsWith("TODO: ");

const REFERENCES: Reference[] = [
  { from: "stats", to: "ministries", read: (d) => [d.ministry] },
  { from: "ministries", to: "stats", read: (d) => d.statIds },
  { from: "ministries", to: "stories", read: (d) => [d.featuredStory] },
  { from: "ministries", to: "media", read: (d) => [d.printId] },
  { from: "churchProjects", to: "countries", read: (d) => [d.country] },
  { from: "churchProjects", to: "media", read: (d) => d.mediaIds },
  {
    from: "churchProjects",
    to: "buildingComponents",
    read: (d) => (d.componentOverrides ?? []).map((o: { componentId: string }) => o.componentId),
  },
  { from: "stories", to: "ministries", read: (d) => [d.ministry] },
  { from: "stories", to: "countries", read: (d) => [d.country] },
  { from: "stories", to: "media", read: (d) => d.mediaIds },
  { from: "pastors", to: "countries", read: (d) => [d.country] },
  { from: "pastors", to: "media", read: (d) => [d.illustrationId] },
  { from: "countries", to: "stats", read: (d) => [...d.statIds, d.pastorStatId] },
  { from: "countries", to: "media", read: (d) => [d.heroMediaId] },
  { from: "leaders", to: "media", read: (d) => [d.portraitId] },
];

export function findProblems(collections: Collections): string[] {
  const problems: string[] = [];
  const ids = new Map(
    Object.entries(collections).map(([name, entries]) => [name, new Set(entries.map((e) => e.id))]),
  );

  for (const { from, to, read } of REFERENCES) {
    for (const entry of collections[from] ?? []) {
      for (const target of read(entry.data)) {
        if (!target || isTodo(target) || ids.get(to)?.has(target)) continue;
        problems.push(`${from}/${entry.id} points to ${to}/${target}, which doesn't exist`);
      }
    }
  }

  const campaigns = new Map<string, string>();
  for (const { id, data } of collections.churchProjects ?? []) {
    if (isTodo(data.zeffyCampaignId)) continue;
    const other = campaigns.get(data.zeffyCampaignId);
    if (other) {
      problems.push(
        `churchProjects/${id} and churchProjects/${other} share zeffyCampaignId ${data.zeffyCampaignId}`,
      );
    }
    campaigns.set(data.zeffyCampaignId, id);
  }

  // The parts of a building have to add up to the goal, or the drawing would lie about what is left.
  for (const { id, data } of collections.churchProjects ?? []) {
    const total = projectParts(data, collections.buildingComponents ?? []).reduce(
      (sum, part) => sum + part.priceUsd,
      0,
    );
    if (total !== data.goalUsd) {
      problems.push(`churchProjects/${id} has a goal of ${data.goalUsd}, but its parts cost ${total}`);
    }
  }

  return problems;
}
