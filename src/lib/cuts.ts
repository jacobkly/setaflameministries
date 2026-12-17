/** Cut shapes for the block print style, as CSS polygons. Made at build time, the same every build. */

function random(seed: number) {
  let state = seed;
  return () => {
    state = (state * 1664525 + 1013904223) % 4294967296;
    return state / 4294967296;
  };
}

/** Rays of light around a point. The custom property --r sets how far they reach. */
export function rays(x: number, y: number, seed = 1): string {
  const next = random(seed);
  const count = 88;
  const points = Array.from({ length: count }, (_, i) => {
    const angle = ((i + next() * 0.6) / count) * Math.PI * 2;
    const reach = i % 2 ? 0.62 + next() * 0.14 : 0.82 + next() * 0.18;
    const [dx, dy] = [Math.cos(angle) * reach, Math.sin(angle) * reach];
    return `calc(${x}% + var(--r) * ${dx.toFixed(3)}) calc(${y}% + var(--r) * ${dy.toFixed(3)})`;
  });
  return `polygon(${points.join(",")})`;
}

/** One edge cut into uneven strokes: [along the edge in %, distance from the edge in rem] per point. */
function strokes(seed: number, count: number, depth: number): [string, string][] {
  const next = random(seed);
  const width = 100 / count;
  return Array.from({ length: count }, (_, i): [string, string][] => [
    [`${(i * width).toFixed(2)}%`, `${((0.69 + next() * 0.31) * depth).toFixed(2)}rem`],
    [
      `${((i + 0.3 + next() * 0.5) * width).toFixed(2)}%`,
      `${(next() ** 0.6 * 0.63 * depth).toFixed(2)}rem`,
    ],
  ]).flat();
}

/** A block whose top edge is cut. The other three functions do the same for their own side. */
export function cutTop(seed: number, count = 150, depth = 3.5): string {
  const edge = strokes(seed, count, depth).map(([along, inset]) => `${along} ${inset}`);
  return `polygon(${edge.join(",")},100% ${depth * 0.86}rem,100% 100%,0 100%)`;
}

export function cutBottom(seed: number, count = 150, depth = 1.25): string {
  const edge = strokes(seed, count, depth).map(([along, inset]) => `${along} calc(100% - ${inset})`);
  return `polygon(${edge.join(",")},100% calc(100% - ${depth * 0.86}rem),100% 0,0 0)`;
}

export function cutRight(seed: number, count = 34, depth = 3.5): string {
  const edge = strokes(seed, count, depth).map(([along, inset]) => `calc(100% - ${inset}) ${along}`);
  return `polygon(0 0,${edge.join(",")},calc(100% - ${depth * 0.86}rem) 100%,0 100%)`;
}

export function cutLeft(seed: number, count = 34, depth = 3.5): string {
  const edge = strokes(seed, count, depth).map(([along, inset]) => `${inset} ${along}`);
  return `polygon(100% 0,${edge.join(",")},${depth * 0.86}rem 100%,100% 100%)`;
}
