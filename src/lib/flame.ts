/**
 * The fire that shows while something loads. It catches as an ember, its color climbs up through the
 * flame, it flickers and starts over. Every frame is the same outline, a bit off each time, and it's held
 * until the next one.
 */
type Point = [x: number, y: number];

const [WIDTH, HEIGHT] = [72, 100];
const FOOT = HEIGHT - 2;
/** Clockwise from the tip of the middle tongue. */
const OUTLINE: Point[] = [
  [41, 0], [43, 13], [48, 25], [47, 37], [50, 43], [55, 37], [57, 24], [62, 38], [69, 53], [70, 68],
  [66, 82], [57, 93], [44, 98], [29, 98], [15, 93], [5, 82], [2, 68], [4, 55], [10, 46], [11, 34],
  [17, 43], [21, 51], [25, 44], [23, 33], [27, 22], [36, 12],
];
const CORE: Point[] = [
  [36, 46], [39, 57], [45, 65], [50, 62], [54, 73], [52, 85], [45, 93], [35, 95], [25, 92], [19, 83],
  [19, 73], [23, 66], [28, 69], [31, 59],
];

/** How tall and wide the fire is, how tall its left, middle and right tongue are, and how big its light core is. */
const FRAMES: [tall: number, wide: number, left: number, middle: number, right: number, core: number][] = [
  [0.12, 0.42, 1, 1, 1, 0],
  [0.22, 0.58, 1.1, 0.9, 1.2, 0],
  [0.36, 0.7, 0.8, 1, 1.15, 0.45],
  [0.5, 0.8, 1.15, 0.95, 0.85, 0.65],
  [0.66, 0.88, 0.85, 1, 1.15, 0.8],
  [0.82, 0.94, 1.15, 1, 0.9, 0.92],
  [0.97, 0.98, 0.9, 1, 1.05, 1],
  [0.94, 1, 1.15, 0.94, 0.85, 0.92],
  [0.98, 0.97, 0.85, 1, 1.12, 1.04],
  [0.95, 1, 1.1, 0.95, 0.9, 0.94],
  [0.98, 0.98, 0.95, 1, 1.08, 1.02],
];
const FULL = 6;

const polygon = (points: Point[]) =>
  `polygon(${points.map(([x, y]) => `${((x / WIDTH) * 100).toFixed(1)}% ${((y / HEIGHT) * 100).toFixed(1)}%`).join(",")})`;

/** The outline scaled down towards its foot. The tips sway, the foot stays. */
function cut(points: Point[], tall: number, wide: number, tongues: [number, number, number], seed: number): string {
  return polygon(
    points.map(([x, y], i) => {
      const up = 1 - y / HEIGHT;
      const tongue = up < 0.45 ? 1 : tongues[x < 20 ? 0 : x < 50 ? 1 : 2]!;
      const sway = Math.sin(seed * 2.4 + up * 4) * 4 * up * tall;
      const rough = Math.sin(seed * 12.9 + i * 78.2) * 1.2;
      return [36 + (x - 36) * wide + sway + rough, FOOT - (FOOT - y) * tall * tongue];
    }),
  );
}

const burn = FRAMES.map(([tall, wide, ...rest], i) => cut(OUTLINE, tall, wide, [rest[0], rest[1], rest[2]], i));
const core = FRAMES.map(([tall, , , , , size], i) => cut(CORE, tall * size, size, [1, 1, 1], i));
const keyframes = (name: string, shapes: string[]) =>
  `@keyframes ${name}{${shapes.map((shape, i) => `${((i / shapes.length) * 100).toFixed(1)}%{clip-path:${shape}}`).join("")}}`;

/** Goes into every page once. The rest of `.kindling` is in base.css. */
export const flameStyles = [
  `.kindling{clip-path:${polygon(OUTLINE)}}`,
  `.kindling::before{clip-path:${burn[FULL]}}`,
  `.kindling::after{clip-path:${core[FULL]}}`,
  keyframes("burn", burn),
  keyframes("core", core),
].join("");
