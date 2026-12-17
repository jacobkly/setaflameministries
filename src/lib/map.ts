/**
 * The map from the Middle East to South Asia, drawn at build time from public-domain Natural Earth
 * data. Only countries: no cities, no pins and no coordinates end up on the page.
 */
import { geoConicEqualArea, geoContains, geoPath } from "d3-geo";
import { createRequire } from "node:module";
import { feature, merge, mesh } from "topojson-client";
import type { GeometryCollection, MultiPolygon, Polygon, Topology } from "topojson-specification";

type World = Topology<{ countries: GeometryCollection<{ name: string }> }>;
type Point = [x: number, y: number];

export const WIDTH = 1600;
export const HEIGHT = 960;
/** Extra land above the map, for pages that put their title on it. */
const NORTH = 420;
const ROW = 9;

/** ISO numbers of the countries on this site. */
const NUMBERS: Record<string, string> = { pakistan: "586", india: "356", nepal: "524", bhutan: "064" };

/** Rough outline of the disputed area in the north. It's only hatched, never outlined or named. */
const DISPUTED: Point[] = [
  [75.4, 32.3], [74.5, 32.7], [73.9, 33.2], [73.5, 34.3], [73.9, 35], [73, 35.7], [72.5, 36.3],
  [73.2, 36.9], [74.6, 37.1], [75.6, 36.8], [76.2, 36.1], [77.6, 35.6], [78.9, 35.9], [80.3, 35.5],
  [80.2, 34.8], [79.4, 34.4], [78.8, 33.6], [79.3, 32.7], [78.6, 32.4], [77.6, 32.9], [76.6, 33.2],
  [76, 32.5],
];

const world = createRequire(import.meta.url)("world-atlas/countries-50m.json") as World;
const shapes = world.objects.countries.geometries;
const projection = geoConicEqualArea()
  .parallels([12, 40])
  .rotate([-74, 0])
  .center([-4, 24.5])
  .scale(1560)
  .translate([WIDTH / 2, HEIGHT / 2])
  .clipExtent([[-20, -NORTH - 20], [WIDTH + 20, HEIGHT + 20]]);

function randomFrom(seed: number) {
  let state = seed;
  return () => (state = (state * 48271) % 2147483647) / 2147483647;
}

const tenth = (value: number) => Math.round(value * 10) / 10;

/** Each point as the step from the one before it, which makes the page a lot smaller. */
function line(points: Point[], closed = true): string {
  const [start, ...rest] = points.map(([x, y]): Point => [tenth(x), tenth(y)]);
  const steps = rest.flatMap(([x, y], i) => {
    const [a, b] = i ? rest[i - 1]! : start!;
    return [tenth(x - a), tenth(y - b)];
  });
  const text = steps.map((step) => `${step < 0 ? "" : " "}${step}`.replace(/\b0\./, ".")).join("");
  return `M${start!.join(" ")}l${text.trimStart()}${closed ? "z" : ""}`;
}

/** Whole pixels are precise enough, and points that fall on the same pixel can go. */
function rings(object: Parameters<ReturnType<typeof geoPath>>[0]): Point[][] {
  const paths = (geoPath(projection)(object) ?? "").split("M").slice(1);
  return paths.map((ring) => {
    const points = ring
      .replace("Z", "")
      .split("L")
      .map((point) => point.split(",").map((part) => Math.round(Number(part))) as Point);
    return points.filter(([x, y], i) => {
      const before = points[i - 1];
      return !before || Math.hypot(x - before[0], y - before[1]) >= 1;
    });
  });
}

/** Closed shapes, without the islands that would only be a dot. */
const shape = (object: Parameters<typeof rings>[0]) =>
  rings(object)
    .filter((ring) => ring.length > 3)
    .map((ring) => line(ring))
    .join("");

const served = Object.entries(NUMBERS).map(([id, number]) => {
  const geometry = shapes.find((shape) => shape.id === number)!;
  const land = feature(world, geometry);
  return { id, outline: shape(land), points: rings(land).flat() };
});
const isServed = (number: unknown) => Object.values(NUMBERS).includes(number as string);
const neighbours = shapes.filter(({ id }) => !isServed(id)) as (Polygon | MultiPolygon)[];

/** Points along the edges of the four countries. The land gets darker further away from them. */
const edge = served.flatMap(({ points }) => points);
const distance = (x: number, y: number) => {
  let best = Infinity;
  for (const [a, b] of edge) best = Math.min(best, (a - x) ** 2 + (b - y) ** 2);
  return Math.sqrt(best);
};

/** Rows of strokes across the whole map. The land under them decides which parts are seen. */
function rows(from: number, to: number): string {
  const random = randomFrom(11);
  const lines: string[] = [];
  for (let y = from; y < to; y += ROW) {
    const [phase, lean] = [random() * 6, random() * 2];
    const top: Point[] = [];
    const bottom: Point[] = [];
    for (let x = 0; x <= WIDTH; x += 32) {
      const wave = Math.sin(x / 90 + phase) * 1.6 + Math.sin(x / 37 + lean) * 1.1;
      const light = Math.exp(-distance(x, y) / 150);
      const half = 0.45 + light * 1.9 + random() * 0.5;
      top.push([x, y + wave - half]);
      bottom.push([x, y + wave + half]);
    }
    lines.push(line([...top, ...bottom.reverse()]));
  }
  return lines.join("");
}

/** One stroke of the gouge: pointed at both ends. */
function stroke(x: number, y: number, length: number, weight: number, bend: number): string {
  return line([
    [x, y],
    [x + length * 0.35, y - bend - weight / 2],
    [x + length * 0.7, y - bend * 0.8 - weight / 2],
    [x + length, y],
    [x + length * 0.68, y - bend * 0.8 + weight / 2],
    [x + length * 0.32, y - bend + weight / 2],
  ]);
}

/** Short waves on the open sea. */
function waves(): string {
  const random = randomFrom(5);
  const land = merge(world, shapes as (Polygon | MultiPolygon)[]);
  const strokes: string[] = [];
  for (let y = 20; y < HEIGHT; y += 26) {
    for (let x = random() * 60; x < WIDTH; x += 40 + random() * 130) {
      const length = 18 + random() * 44;
      const onLand = [x - 8, x + length / 2, x + length + 8].some((at) =>
        geoContains(land, projection.invert!([at, y])!),
      );
      if (!onLand) strokes.push(stroke(x, y, length, 1.6 + random() * 1.2, 2 + random() * 3));
    }
  }
  return strokes.join("");
}

/** Marks left on the four countries, so they look printed and not filled in. */
function marks(): string {
  const random = randomFrom(21);
  const strokes: string[] = [];
  const xs = edge.map(([x]) => x);
  const ys = edge.map(([, y]) => y);
  for (let y = Math.min(...ys); y < Math.max(...ys); y += 13) {
    for (let x = Math.min(...xs) + random() * 60; x < Math.max(...xs); x += 60 + random() * 150) {
      strokes.push(stroke(x, y + random() * 6, 24 + random() * 60, 1.4 + random() * 1.6, random() * 4 - 1));
    }
  }
  return strokes.join("");
}

function disputed() {
  const points = DISPUTED.map((spot) => projection(spot)!);
  const [xs, ys] = [points.map(([x]) => x), points.map(([, y]) => y)];
  const random = randomFrom(3);
  const [left, right] = [Math.min(...xs), Math.max(...xs)];
  const [top, bottom] = [Math.min(...ys), Math.max(...ys)];
  const lines: string[] = [];
  for (let x = left - (bottom - top); x < right; x += 8) {
    const weight = 1 + random() * 0.8;
    const run = bottom - top;
    lines.push(
      line([[x, bottom], [x + run, top], [x + run + weight * 1.6, top], [x + weight * 1.6, bottom]]),
    );
  }
  return { area: line(points), hatch: lines.join("") };
}

export const map = {
  served: served.map(({ id, outline }) => ({ id, outline })),
  land: shape(merge(world, neighbours)),
  borders: rings(mesh(world, world.objects.countries, (a, b) => a !== b))
    .filter((ring) => ring.length > 1)
    .map((ring) => line(ring, false))
    .join(""),
  rows: rows(0, HEIGHT),
  north: rows(-NORTH, 0),
  waves: waves(),
  marks: marks(),
  disputed: disputed(),
};
