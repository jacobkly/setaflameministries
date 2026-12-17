/**
 * The vigil for direction C: one candle, then three, then a crowd, all on one canvas.
 * The page draws it live. `node scripts/art/vigil.ts` saves the same drawing as still images.
 */

export interface Sprites {
  flame: CanvasImageSource;
  wax: CanvasImageSource;
  field: CanvasImageSource;
}

/** Where the picture sits on the canvas, in canvas pixels. */
export interface Frame {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** Center, flame height (both as a share of the frame), how lit, and how far out of focus. */
type Candle = [x: number, size: number, lit: number, blur: number];

export interface Moment {
  candles: Candle[];
  /** How many of the small lights are burning. */
  lights: number;
  /** How close the camera is to the small lights, and how bright they are. */
  zoom: number;
  level: number;
  /** Light that falls on a candle that isn't burning. */
  ambient: number;
}

export const CROWD = 280;
const ASPECT = 4 / 5;

const far = { lights: 0, zoom: 1.8, level: 1, ambient: 0.1 };
const [gone, waiting, hidden]: Candle[] = [
  [2.1, 0.8, 1, 1],
  [0.3, 0.06, 0, 1],
  [0.12, 0.04, 0, 1],
];
const yours: Candle = [0.5, 0.02, 0, 1];

export const moments = {
  one: { ...far, candles: [[0.5, 0.36, 1, 0], waiting, hidden, yours] },
  pair: { ...far, ambient: 0.3, candles: [[0.7, 0.33, 1, 0], [0.3, 0.3, 1, 0], hidden, yours] },
  freedom: {
    ...far,
    candles: [[0.66, 0.38, 1, 0], [0.32, 0.17, 1, 0.6], [0.12, 0.1, 1, 1], yours],
  },
  pastors: {
    ...far,
    candles: [[1.2, 0.6, 0.6, 1], [0.6, 0.38, 1, 0], [0.24, 0.18, 1, 0.6], yours],
  },
  churches: { ...far, candles: [gone, [1.22, 0.6, 0.6, 1], [0.5, 0.4, 1, 0], yours] },
  four: { ...far, lights: 4, candles: [gone, gone, [1.5, 0.7, 0.4, 1], yours] },
  crowd: { ...far, lights: CROWD, zoom: 1, candles: [gone, gone, gone, yours] },
  last: {
    lights: CROWD,
    zoom: 1,
    level: 0.3,
    ambient: 0.75,
    candles: [gone, gone, gone, [0.5, 0.38, 0, 0]],
  },
} satisfies Record<string, Moment>;

const clamp = (value: number) => Math.min(1, Math.max(0, value));
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const ease = (t: number) => clamp(t) ** 2 * (3 - 2 * clamp(t));

/** A candle catches light only once it has nearly arrived. */
export function between(a: Moment, b: Moment, t: number): Moment {
  const late = ease((t - 0.55) / 0.45);
  return {
    lights: mix(a.lights, b.lights, t),
    zoom: mix(a.zoom, b.zoom, t),
    level: mix(a.level, b.level, t),
    ambient: mix(a.ambient, b.ambient, t),
    candles: a.candles.map(([x, size, lit, blur], i): Candle => {
      const next = b.candles[i];
      return [
        mix(x, next[0], t),
        mix(size, next[1], t),
        mix(lit, next[2], next[2] > lit ? late : t),
        mix(blur, next[3], t),
      ];
    }),
  };
}

const random = (n: number) => {
  const value = Math.sin(n * 12.9898) * 43758.5453;
  return value - Math.floor(value);
};

interface Light {
  x: number;
  y: number;
  size: number;
  cell: number;
}

/** The first four stand for the countries. The rest keep their distance from each other. */
const crowd: Light[] = (() => {
  const place = (x: number, size: number, rise = 0): Light => {
    const focus = Math.log2(size / 0.05);
    const cell = Math.min(focus > 0 ? 2 : 3, Math.floor(Math.abs(focus) * 2));
    return { x, y: 0.26 + 5.4 * size + rise, size, cell };
  };
  const lights = [place(0.34, 0.062), place(0.6, 0.048), place(0.46, 0.04), place(0.71, 0.058)];
  const near = (a: Light, b: Light) => Math.hypot(a.x - b.x, (a.y - b.y) * 0.9) / (a.size + b.size + 0.02);
  for (let i = 4; i < CROWD; i++) {
    let best = { space: -1, light: lights[0] };
    for (let n = 0; n < 24; n++) {
      const size = 0.125 * 0.11 ** (random(i * 31 + n * 2.7) ** 0.8);
      const rise = (random(i * 7 + n * 3.1) - 0.4) * 0.07;
      const light = place(mix(0.03, 0.97, random(i * 17 + n * 5.3 + 0.5)), size, rise);
      const space = Math.min(...lights.map((other) => near(light, other)));
      if (space > best.space) best = { space, light };
    }
    lights.push(best.light);
  }
  const reach = ({ x, y }: Light) => Math.hypot(x - 0.5, y - 0.55);
  return [...lights.slice(0, 4), ...lights.slice(4).sort((a, b) => reach(a) - reach(b))];
})();

// Measures of the sprites: the foot and height of the flame in each picture.
const FLAME = { x: 500, foot: 900, height: 560, width: 1000, full: 1500 };
const CELL = { size: 256, heights: [170, 150, 110, 46] };

const sway = (time: number, seed: number) =>
  0.03 * Math.sin(time * 0.9 + seed) +
  0.02 * Math.sin(time * 1.7 + seed * 2) +
  0.008 * Math.sin(time * 4.3 + seed * 5);

function drawCell(
  context: CanvasRenderingContext2D,
  field: CanvasImageSource,
  cell: number,
  x: number,
  y: number,
  scale: number,
) {
  const { size, heights } = CELL;
  const foot = size / 2 + heights[cell] * 0.52;
  context.drawImage(
    field,
    cell * size,
    0,
    size,
    size,
    x - (size / 2) * scale,
    y - foot * scale,
    size * scale,
    size * scale,
  );
}

/** Cuts the flame into thin rows and leans each one a little more than the row below it. */
function drawFlame(
  context: CanvasRenderingContext2D,
  flame: CanvasImageSource,
  x: number,
  y: number,
  height: number,
  lean: number,
) {
  const scale = height / FLAME.height;
  const width = FLAME.width * scale;
  const left = x - FLAME.x * scale;
  const top = y - FLAME.foot * scale;
  const bottom = Math.round(top + FLAME.full * scale);
  const tip = Math.round(y - height * 1.15);
  const foot = Math.round(y);
  const row = (from: number, to: number, shift: number) =>
    context.drawImage(
      flame,
      0,
      (from - top) / scale,
      FLAME.width,
      (to - from) / scale,
      left + shift,
      from,
      width,
      to - from,
    );

  row(Math.ceil(top), tip, lean * height * 1.15 ** 2);
  for (let from = tip; from < foot; from += 4) {
    const to = Math.min(from + 4, foot);
    row(from, to, lean * height * ((y - from) / height) ** 2);
  }
  row(foot, bottom - 1, 0);
}

export function draw(
  context: CanvasRenderingContext2D,
  sprites: Sprites,
  frame: Frame,
  moment: Moment,
  background: string,
  time = 0,
) {
  const { canvas } = context;
  context.globalCompositeOperation = "source-over";
  context.globalAlpha = 1;
  context.fillStyle = background;
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.globalCompositeOperation = "lighter";

  const width = Math.min(frame.width, frame.height * ASPECT);
  const height = width / ASPECT;
  const left = frame.x + (frame.width - width) / 2;
  const top = frame.y + (frame.height - height) / 2;

  // A small light behind your flame would shine through it.
  const [at, tallest, lit, blur] = moment.candles[3];
  const flame = { reach: 0.2 * tallest, foot: 0.42 + 0.72 * tallest, level: lit * (1 - blur) };

  for (let i = 0; i < Math.min(CROWD, Math.ceil(moment.lights)); i++) {
    const { size, cell } = crowd[i];
    const x = 0.5 + (crowd[i].x - 0.5) * moment.zoom;
    const y = 0.55 + (crowd[i].y - 0.55) * moment.zoom;
    const behind = Math.abs(x - at) < flame.reach && y < flame.foot + size;
    const flicker = 0.86 + 0.14 * Math.sin(time * (1.1 + random(i)) + i);
    context.globalAlpha =
      clamp(moment.lights - i) * moment.level * flicker * (behind ? 1 - flame.level : 1);
    drawCell(
      context,
      sprites.field,
      cell,
      left + x * width,
      top + y * height,
      (size * moment.zoom * height) / CELL.heights[cell],
    );
  }

  moment.candles.forEach(([x, size, lit, blur], i) => {
    if (size < 0.05 || x > 1.8) return;
    const footX = left + x * width;
    const footY = top + (0.42 + 0.72 * size) * height;
    const tall = size * height;
    const sharp = clamp(1 - blur / 0.5);

    const scale = tall / FLAME.height;
    context.globalAlpha = sharp * Math.max(lit, moment.ambient);
    if (context.globalAlpha > 0) {
      // The candle stands in front of the crowd, so it has to cover it first.
      context.globalCompositeOperation = "source-over";
      context.globalAlpha = sharp;
      context.fillRect(footX - 0.3 * tall, footY + 0.05 * tall, 0.6 * tall, height);
      context.globalCompositeOperation = "lighter";
      context.globalAlpha = sharp * Math.max(lit, moment.ambient);
      context.drawImage(
        sprites.wax,
        footX - FLAME.x * scale,
        footY - FLAME.foot * scale,
        FLAME.width * scale,
        FLAME.full * scale,
      );
    }
    if (lit <= 0) return;

    const flicker = 0.95 + 0.05 * Math.sin(time * 2.3 + i * 2) * Math.sin(time * 0.7 + i);
    const burning = tall * (0.3 + 0.7 * lit) * (0.98 + 0.02 * Math.sin(time * 1.3 + i));
    context.globalAlpha = sharp * lit * flicker;
    if (sharp > 0) drawFlame(context, sprites.flame, footX, footY, burning, sway(time, i * 2.4));

    const disc = clamp((blur - 0.6) / 0.4);
    context.globalAlpha = (1 - sharp) * (1 - disc) * lit * flicker;
    drawCell(context, sprites.field, 2, footX, footY, burning / CELL.heights[2]);
    context.globalAlpha = disc * 0.8 * lit * flicker;
    const spread = Math.min(burning / CELL.heights[3], (0.2 * height) / 44);
    drawCell(context, sprites.field, 3, footX, footY, spread);
  });
}
