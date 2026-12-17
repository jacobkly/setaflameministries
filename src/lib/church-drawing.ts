/**
 * Draws a church as an isometric block print, one layer for each part. The layers can stand apart,
 * so every part can be seen, or stand together as a finished building. Runs at build time.
 */

type Point = [x: number, y: number];
type Spot = [x: number, y: number, z: number];

/** One flat shape in a layer. Cuts are the marks a gouge would leave, so they show the black. */
interface Shape {
  kind: "face" | "cut" | "hole";
  d: string;
}

export interface Layer {
  id: string;
  shapes: Shape[];
  /** Where the number of this part goes, and which side of it the line ends on. */
  label: Point;
  /** How far the layer is moved to stand apart from the one below it. */
  shift: Point;
  /** The area that is inked when the part is paid for by this share, from 0 to 1. */
  share: (part: number) => string;
}

const UNIT = 30;
const HEIGHT = 3.2;

const SIZES = {
  2000: { width: 10, depth: 7, rise: 2.1, windows: 3, trusses: 5 },
  10000: { width: 15, depth: 9, rise: 2.6, windows: 5, trusses: 7 },
};
/** How far up each layer moves when the building comes apart. A bigger one needs more room. */
const GAPS = {
  2000: { floor: 85, inside: 175, walls: 375, lights: 520, trusses: 650, roofing: 800 },
  10000: { floor: 95, inside: 195, walls: 430, lights: 620, trusses: 780, roofing: 960 },
};
export type Tier = keyof typeof SIZES;

const iso = ([x, y, z]: Spot): Point => [(x - y) * 0.866 * UNIT, ((x + y) * 0.5 - z) * UNIT];
const mix = (a: Point, b: Point, t: number): Point => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const path = (points: Point[]) =>
  `M${points.map(([x, y]) => `${+x.toFixed(1)} ${+y.toFixed(1)}`).join("L")}z`;

function randomFrom(seed: number) {
  let state = seed;
  return () => (state = (state * 48271) % 2147483647) / 2147483647;
}

export function drawChurch(tier: Tier, { apart }: { apart: boolean }) {
  const { width, depth, rise, windows, trusses } = SIZES[tier];
  const random = randomFrom(tier + 7);
  const big = tier === 10000;
  const gaps = GAPS[tier];

  /** A stroke that starts and ends in a point and is widest somewhere in the middle. */
  const gouge = (a: Point, b: Point, weight: number): Point[] => {
    const length = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const normal: Point = [-(b[1] - a[1]) / length, (b[0] - a[0]) / length];
    const at = (t: number, side: number): Point => {
      const [x, y] = mix(a, b, t);
      const out = side * weight * (0.35 + random() * 0.3);
      return [x + normal[0] * out, y + normal[1] * out];
    };
    return [a, at(0.28, 1), at(0.7, 1), b, at(0.66, -1), at(0.3, -1)];
  };

  const layer = () => {
    const shapes: Shape[] = [];
    const face = (...spots: Spot[]) => void shapes.push({ kind: "face", d: path(spots.map(iso)) });
    const hole = (...spots: Spot[]) => void shapes.push({ kind: "hole", d: path(spots.map(iso)) });
    /** All the strokes on one face are one path, to keep the page small. */
    const cuts = (lines: [Spot, Spot][], weight: number) =>
      void shapes.push({
        kind: "cut",
        d: lines.map(([a, b]) => path(gouge(iso(a), iso(b), weight))).join(""),
      });
    const box = ([x0, y0, z0]: Spot, [x1, y1, z1]: Spot) => {
      face([x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]);
      face([x1, y1, z0], [x1, y0, z0], [x1, y0, z1], [x1, y1, z1]);
      face([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]);
    };
    /** A long thin piece of wood. */
    const beam = (a: Spot, b: Spot, weight: number) => {
      const [from, to] = [iso(a), iso(b)];
      const length = Math.hypot(to[0] - from[0], to[1] - from[1]);
      const normal: Point = [
        (-(to[1] - from[1]) / length) * (weight / 2),
        ((to[0] - from[0]) / length) * (weight / 2),
      ];
      const corners = [from, to].flatMap(([x, y], i): Point[] => {
        const pair: Point[] = [
          [x + normal[0], y + normal[1]],
          [x - normal[0], y - normal[1]],
        ];
        return i ? pair.reverse() : pair;
      });
      shapes.push({ kind: "face", d: path(corners) });
    };
    return { shapes, face, hole, cuts, box, beam };
  };

  /** Courses of brick on a wall: long cuts between the rows and short ones between the bricks. */
  const bricks = (length: number, top: number, at: (along: number, z: number) => Spot, lit: boolean) => {
    const lines: [Spot, Spot][] = [];
    const row = 0.4;
    for (let i = 1; i * row <= top + 0.01; i++) {
      const z = i * row;
      for (let from = 0; from < length; ) {
        const to = Math.min(from + 2 + random() * 3, length);
        if (z < top - 0.01) lines.push([at(from, z), at(to, z)]);
        from = to + (lit ? 0.12 : 0);
      }
      for (let along = (i % 2 ? 0.45 : 0.95) + random() * 0.1; along < length; along += 1) {
        lines.push([at(along, z - row), at(along, z)]);
      }
    }
    return lines;
  };

  const layers: Layer[] = [];
  const left = iso([0, depth, 0]);
  const right = iso([width, 0, 0]);
  const add = (
    id: string,
    { shapes }: { shapes: Shape[] },
    shift: Point,
    label: Point,
    share?: Layer["share"],
  ) => {
    // Most parts fill from left to right.
    const across = (part: number) => {
      const x = left[0] - 60 + (right[0] - left[0] + 120) * part;
      return `M${left[0] - 200} -900H${x.toFixed(0)}L${(x - 18).toFixed(0)} 900H${left[0] - 200}z`;
    };
    layers.push({ id, shapes, shift: apart ? shift : [0, 0], label, share: share ?? across });
  };

  // Foundation: a ring of stone with packed earth inside.
  {
    const { shapes, face, hole, cuts } = layer();
    const [out, low] = [0.45, -0.95];
    const [x0, y0, x1, y1] = [-out, -out, width + out, depth + out];
    face([x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]);
    hole([0.35, 0.35, 0], [width - 0.35, 0.35, 0], [width - 0.35, depth - 0.35, 0], [0.35, depth - 0.35, 0]);
    face([x0, y1, low], [x1, y1, low], [x1, y1, 0], [x0, y1, 0]);
    face([x1, y1, low], [x1, y0, low], [x1, y0, 0], [x1, y1, 0]);
    const stones = (length: number, at: (along: number, z: number) => Spot) => {
      const lines: [Spot, Spot][] = [];
      for (let along = 0.2; along < length; along += 0.6 + random() * 0.6) {
        const lean = random() * 0.3 - 0.15;
        const middle = low * (0.4 + random() * 0.25);
        lines.push([at(along, -0.02), at(along + lean, middle)]);
        lines.push([at(along + 0.35, middle), at(along + 0.35 - lean, low)]);
        lines.push([at(along - 0.3, middle), at(along + 0.7, middle + lean * 0.4)]);
      }
      return lines;
    };
    cuts(stones(width + out, (x, z) => [x, y1, z]), 4);
    cuts(stones(depth + out, (y, z) => [x1, y, z]), 3);
    add("foundation", { shapes }, [0, 0], iso([x0, y1, low / 2]));
  }

  // Floor: a flat slab, scraped level.
  {
    const { shapes, box, cuts } = layer();
    box([0, 0, 0], [width, depth, 0.28]);
    const marks: [Spot, Spot][] = [];
    for (let y = 0.5; y < depth; y += 0.5) {
      const from = random() * width * 0.5;
      marks.push([
        [from, y, 0.28],
        [from + width * (0.2 + random() * 0.3), y, 0.28],
      ]);
    }
    cuts(marks, 2.4);
    add("floor", { shapes }, [0, -gaps.floor], iso([0, depth, 0.14]));
  }

  // On the floor: something to sit on, Bibles at the front, and sound in the bigger church.
  {
    const { shapes, box, cuts, face } = layer();
    if (big) {
      for (let x = 4; x < width - 1.2; x += 1.9) {
        for (const y of [0.9, 5]) {
          box([x, y, 0.45], [x + 0.55, y + 3.1, 0.62]);
          box([x + 0.1, y + 0.3, 0], [x + 0.4, y + 0.5, 0.45]);
          box([x + 0.1, y + 2.6, 0], [x + 0.4, y + 2.8, 0.45]);
        }
      }
    } else {
      for (let x = 3; x < width - 1; x += 1.7) {
        for (let y = 0.7; y < depth - 1; y += 1.45) {
          face([x, y, 0], [x + 1.3, y, 0], [x + 1.3, y + 1, 0], [x, y + 1, 0]);
          cuts(
            [0.25, 0.5, 0.75].map((t): [Spot, Spot] => [
              [x + 0.1, y + t, 0],
              [x + 1.2, y + t, 0],
            ]),
            2.2,
          );
        }
      }
    }
    add("seating", { shapes }, [0, -gaps.inside], iso([width, 1, 0]));
  }
  if (big) {
    const { shapes, box, beam, cuts } = layer();
    box([0.5, 3.2, 0], [1.8, 4.5, 2.5]);
    const cone = (z: number, size: number): [Spot, Spot][] =>
      Array.from({ length: 10 }, (_, i) => {
        const angle = (i / 10) * Math.PI * 2;
        const at = (reach: number): Spot => [
          1.8,
          3.85 + Math.cos(angle) * size * reach,
          z + Math.sin(angle) * size * reach,
        ];
        return [at(0.35), at(1)];
      });
    cuts([...cone(0.8, 0.5), ...cone(1.9, 0.32)], 3.4);
    beam([3.1, 4.5, 0], [3.1, 4.5, 1.7], 3.5);
    beam([3.1, 4.5, 1.7], [3.1, 4, 2], 6);
    add("sound", { shapes }, [0, -gaps.inside], iso([0.5, 4.5, 2.3]));
  }
  {
    const { shapes, box, cuts } = layer();
    const stacks = big ? [5.4, 6.6, 7.8] : [1.2, 2.6, 4];
    stacks.forEach((y, n) => {
      for (let i = 0; i < 4 + (n % 2); i++) {
        const [x, z] = [0.9 + random() * 0.12, i * 0.27];
        box([x, y, z], [x + 1.25, y + 0.85, z + 0.25]);
        cuts(
          [
            [
              [x + 0.12, y + 0.85, z + 0.12],
              [x + 1.2, y + 0.85, z + 0.12],
            ],
          ],
          2,
        );
      }
    });
    add("bibles", { shapes }, [0, -gaps.inside], iso([0.9, stacks[2] + 0.85, 0.6]));
  }

  // Walls: the insides of the two far ones, then the outsides of the two near ones.
  const gable = (x: number): Spot[] => [
    [x, depth, 0],
    [x, 0, 0],
    [x, 0, HEIGHT],
    [x, depth / 2, HEIGHT + rise],
    [x, depth, HEIGHT],
  ];
  const openings = Array.from({ length: windows }, (_, i) => {
    const gap = width / windows;
    return [gap * (i + 0.5) - 0.62, gap * (i + 0.5) + 0.62] as const;
  });
  const door = [depth / 2 - 0.85, depth / 2 + 0.85] as const;
  const [sill, head, doorHead] = [1.05, 2.45, 2.5];
  const windowAt = ([x0, x1]: readonly [number, number], y: number, grow = 0): Spot[] => [
    [x0 - grow, y, sill - grow],
    [x1 + grow, y, sill - grow],
    [x1 + grow, y, head + grow],
    [x0 - grow, y, head + grow],
  ];
  const doorAt = (x: number, grow = 0): Spot[] => [
    [x, door[1] + grow, 0],
    [x, door[0] - grow, 0],
    [x, door[0] - grow, doorHead + grow],
    [x, door[1] + grow, doorHead + grow],
  ];
  {
    const { shapes, face, hole, cuts } = layer();
    if (apart) {
      face(...gable(0));
      cuts(
        Array.from({ length: 16 }, (_, i): [Spot, Spot] => {
          const y = (depth * (i + 0.5)) / 16;
          const top = HEIGHT + rise * (1 - Math.abs(y - depth / 2) / (depth / 2));
          return [
            [0, y, 0.1],
            [0, y, top * (0.75 + random() * 0.2)],
          ];
        }),
        7,
      );
      face([0, 0, 0], [width, 0, 0], [width, 0, HEIGHT], [0, 0, HEIGHT]);
      cuts(
        Array.from({ length: width * 2 }, (_, i): [Spot, Spot] => [
          [(i + 0.5) / 2, 0, 0.1],
          [(i + 0.5) / 2, 0, HEIGHT * (0.6 + random() * 0.35)],
        ]),
        7,
      );
    }
    face([0, depth, 0], [width, depth, 0], [width, depth, HEIGHT], [0, depth, HEIGHT]);
    cuts(bricks(width, HEIGHT, (x, z) => [x, depth, z], false), 4.2);
    for (const opening of openings) hole(...windowAt(opening, depth));
    face(...gable(width));
    const slope = (y: number) => HEIGHT + rise * (1 - Math.abs(y - depth / 2) / (depth / 2));
    cuts(
      bricks(depth, HEIGHT + rise, (y, z) => [width, y, z], true).filter(
        ([a, b]) => a[2] < slope(a[1]) - 0.1 && b[2] < slope(b[1]) - 0.1,
      ),
      2.4,
    );
    hole(...doorAt(width));
    // Walls fill from the ground up.
    const share = (part: number) => {
      const z = (HEIGHT + rise) * part;
      const top = [iso([0, depth, z]), iso([width, depth, z]), iso([width, 0, z])];
      return path([...top, [right[0] + 40, 900], [left[0] - 40, 900]]);
    };
    add("walls", { shapes }, [0, -gaps.walls], iso([0, depth, HEIGHT / 2]), share);
  }

  // Doors and windows stand just outside the holes they fit in.
  {
    const { shapes, face, hole, cuts } = layer();
    const out = apart ? 1.5 : 0;
    for (const opening of openings) {
      const [x0, x1] = opening;
      face(...windowAt(opening, depth + out, 0.12));
      const middle = (x0 + x1) / 2;
      for (const [from, to] of [
        [x0 + 0.06, middle - 0.06],
        [middle + 0.06, x1 - 0.06],
      ]) {
        hole([from, depth + out, sill + 0.08], [to, depth + out, sill + 0.08], [to, depth + out, head - 0.08], [from, depth + out, head - 0.08]);
      }
    }
    face(...doorAt(width + out, 0.06));
    cuts(
      [0.25, 0.5, 0.75].map((t): [Spot, Spot] => {
        const y = door[0] + (door[1] - door[0]) * t;
        return [
          [width + out, y, 0.1],
          [width + out, y, doorHead - 0.1],
        ];
      }),
      3,
    );
    add("doors-windows", { shapes }, [0, -gaps.walls], iso([width + out, door[0], 1]));
  }

  // Lights hang from one wire that runs the length of the room.
  {
    const { shapes, beam } = layer();
    const [y, z] = [depth / 2, HEIGHT];
    const count = big ? 4 : 3;
    beam([0.6, y, z], [width - 0.6, y, z], 3);
    for (let i = 0; i < count; i++) {
      const x = (width * (i + 0.5)) / count;
      beam([x, y, z], [x, y, z - 0.7], 2.5);
      const [cx, cy] = iso([x, y, z - 1]);
      const star = Array.from({ length: 28 }, (_, n): Point => {
        const reach = n % 2 ? 9 : 17 + random() * 6;
        const angle = (n / 28) * Math.PI * 2;
        return [cx + Math.cos(angle) * reach, cy + Math.sin(angle) * reach];
      });
      shapes.push({ kind: "face", d: path(star) });
    }
    if (apart) add("lights", { shapes }, [0, -gaps.lights], iso([width - 0.6, y, z]));
  }

  // Roof structure: a row of trusses, tied together along the top and the sides.
  {
    const { shapes, beam } = layer();
    const ridge = HEIGHT + rise;
    for (let i = 0; i < trusses; i++) {
      const x = 0.1 + ((width - 0.2) * i) / (trusses - 1);
      beam([x, 0, HEIGHT], [x, depth, HEIGHT], 4.5);
      beam([x, depth / 2, HEIGHT], [x, depth / 2, ridge], 4);
      beam([x, depth / 4, HEIGHT], [x, depth / 4, HEIGHT + rise / 2], 3);
      beam([x, (depth * 3) / 4, HEIGHT], [x, (depth * 3) / 4, HEIGHT + rise / 2], 3);
      beam([x, 0, HEIGHT], [x, depth / 2, ridge], 6);
      beam([x, depth, HEIGHT], [x, depth / 2, ridge], 6);
    }
    for (const [y, z] of [
      [0, HEIGHT],
      [depth / 2, ridge],
      [(depth * 3) / 4, HEIGHT + rise / 2],
      [depth, HEIGHT],
    ]) {
      beam([0, y, z], [width, y, z], 5);
    }
    if (apart) add("roof-structure", { shapes }, [0, -gaps.trusses], iso([0, depth, HEIGHT]));
  }

  // Roofing: metal sheets, with a cut along every fold.
  {
    const { shapes, face, cuts } = layer();
    const [over, drop] = [0.55, 0.28];
    const ridge = HEIGHT + rise + 0.12;
    const eave = HEIGHT - drop;
    const [x0, x1] = [-over, width + over];
    face([x0, depth / 2, ridge], [x1, depth / 2, ridge], [x1, -over, eave], [x0, -over, eave]);
    face([x0, depth / 2, ridge], [x1, depth / 2, ridge], [x1, depth + over, eave], [x0, depth + over, eave]);
    const folds: [Spot, Spot][] = [];
    for (let x = x0 + 0.35; x < x1 - 0.1; x += 0.42) {
      const start = 0.04 + random() * 0.1;
      const end = 0.8 + random() * 0.2;
      const at = (t: number): Spot => [
        x,
        depth / 2 + (depth / 2 + over) * t,
        ridge + (eave - ridge) * t,
      ];
      folds.push([at(start), at(end)]);
    }
    cuts(folds, 5.5);
    add("roofing", { shapes }, [0, -gaps.roofing], iso([x0, depth + over, eave]));
  }

  return { layers, box: frame(layers) };
}

/** The part of the drawing that has ink in it, with room for the numbers. */
function frame(layers: Layer[]) {
  const points = layers.flatMap(({ shapes, shift }) =>
    shapes.flatMap(({ d }) =>
      [...d.matchAll(/(-?[\d.]+) (-?[\d.]+)/g)].map(([, x, y]): Point => [+x + shift[0], +y + shift[1]]),
    ),
  );
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  const [x, y] = [Math.min(...xs), Math.min(...ys)];
  return { x, y, width: Math.max(...xs) - x, height: Math.max(...ys) - y };
}
