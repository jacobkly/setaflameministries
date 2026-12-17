"""A small wood engraver.

Every mark is a gouge stroke that follows a direction field, with tapered ends,
a hand wobble and a hard edge. Light is made only by how wide and how close the
cuts are, so a print has two flat inks on black and no gradients anywhere.
"""

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom


class Block:
    def __init__(self, width, height, seed=1, scale=2):
        self.w, self.h, self.s = width, height, scale
        self.W, self.H = width * scale, height * scale
        y, x = np.mgrid[0 : self.H, 0 : self.W].astype(np.float32)
        self.x, self.y = x / scale, y / scale
        self.rng = np.random.default_rng(seed)
        self.ink = np.zeros((self.H, self.W), np.uint8)  # 0 black, 1 paper, 2 fire
        self.wobble = self.noise(90) * 0.55 + self.noise(28) * 0.22
        self.grit = self.noise(2.2)

    def noise(self, size):
        """Smooth noise around 0 with a feature size in final pixels."""
        rows, cols = int(self.h / size) + 4, int(self.w / size) + 4
        grid = self.rng.normal(0, 1, (rows, cols)).astype(np.float32)
        big = zoom(grid, (self.H / (rows - 3), self.W / (cols - 3)), order=3)
        return big[: self.H, : self.W]

    # Shapes -----------------------------------------------------------------

    def polygon(self, points, smooth=False):
        if smooth:
            points = spline(points)
        image = Image.new("L", (self.W, self.H), 0)
        ImageDraw.Draw(image).polygon(
            [(px * self.s, py * self.s) for px, py in points], fill=255
        )
        return np.asarray(image) > 127

    def below(self, points):
        """Everything under a line that runs through the given points."""
        xs, ys = zip(*points)
        line = np.interp(self.x[0], xs, ys)
        line = gaussian_filter(line, 14 * self.s)
        line = line + self.noise(60)[0] * 1.6 + self.noise(9)[0] * 0.5
        return self.y > line[None, :], line

    def ellipse(self, cx, cy, rx, ry):
        return ((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2 < 1

    def rim(self, mask, light, width, spread=0.1):
        """The strip just inside a shape's edge on the side that faces the light."""
        depth = distance_transform_edt(mask) / self.s
        gy, gx = np.gradient(gaussian_filter(mask.astype(np.float32), 3 * self.s))
        lx, ly = self.x - light[0], self.y - light[1]
        facing = (gx * lx + gy * ly) / (np.hypot(gx, gy) * np.hypot(lx, ly) + 1e-6)
        return mask & (depth < width * np.clip((facing - spread) * 1.6, 0, 1) + 0.0)

    # Cuts -------------------------------------------------------------------

    def cut(self, mask, tone, across, along, gap, length, ink, jitter=0.35):
        """Carve strokes: `across` counts lines, `along` runs down each one."""
        phase = across / gap + self.wobble
        line = np.floor(phase)
        offset = np.abs(phase - line - 0.5) * 2
        step = along / length + chance(line, 1)
        stroke = np.floor(step)
        t = step - stroke
        size = 1 - jitter * chance(line * 7 + stroke * 131, 2)
        taper = np.clip(np.minimum(t * 5.5, (1 - t) * 2.6), 0, 1) ** 0.75
        width = np.clip(tone, 0, 0.94) * size * taper + self.grit * 0.035
        self.ink[mask & (offset < width) & (tone > 0.015)] = ink

    def fill(self, mask, ink):
        self.ink[mask] = ink

    def burst(self, mask, tone, centre, ink, gap=11, length=70, start=30, end=1800, jitter=0.5, turn=0.0):
        """Single gouge strokes that fly out from a point, each one slightly off."""
        rng = self.rng
        layer = Image.new("L", (self.W, self.H), 0)
        draw = ImageDraw.Draw(layer)
        r = start
        while r < end:
            long = length * (0.55 + 0.75 * min(r / 500, 1))
            count = int(2 * np.pi * (r + long / 2) / gap)
            angles = (np.arange(count) + rng.uniform(-0.28, 0.28, count)) * 2 * np.pi / count + rng.uniform(0, 6)
            for angle in angles:
                r0 = r + rng.uniform(-jitter, jitter) * long
                r1 = r0 + long * rng.uniform(0.7, 1.35)
                mid = (r0 + r1) / 2
                px, py = centre[0] + np.cos(angle) * mid, centre[1] + np.sin(angle) * mid
                ix, iy = int(px * self.s), int(py * self.s)
                if not (0 <= ix < self.W and 0 <= iy < self.H):
                    continue
                t = float(tone[iy, ix])
                if t < 0.05 or r0 < start * 0.8:
                    continue
                half = gap * 0.5 * t * rng.uniform(0.72, 1.12)
                draw.polygon(self.gouge(centre, angle + turn * rng.uniform(-1, 1), r0, r1, half, rng), fill=255)
            r += long * 0.92
        self.ink[(np.asarray(layer) > 127) & mask] = ink

    def gouge(self, centre, angle, r0, r1, half, rng):
        """A V-tool cut: in at a point, widest past the middle, out with a short tail."""
        bend = rng.uniform(-0.035, 0.035) * (r1 - r0)
        left, right = [], []
        for t, w in ((0, 0), (0.16, 0.5), (0.4, 0.92), (0.66, 1), (0.86, 0.66), (1, 0)):
            rr = r0 + (r1 - r0) * t
            side = bend * np.sin(np.pi * t)
            x = centre[0] + np.cos(angle) * rr - np.sin(angle) * side
            y = centre[1] + np.sin(angle) * rr + np.cos(angle) * side
            w1, w2 = half * w * rng.uniform(0.82, 1.12), half * w * rng.uniform(0.82, 1.12)
            left.append(((x - np.sin(angle) * w1) * self.s, (y + np.cos(angle) * w1) * self.s))
            right.append(((x + np.sin(angle) * w2) * self.s, (y - np.cos(angle) * w2) * self.s))
        return left + right[::-1]

    def nicks(self, mask, count, size, ink, seed=3):
        """Loose single cuts: stars, chaff, dust."""
        rng = np.random.default_rng(seed)
        layer = Image.new("L", (self.W, self.H), 0)
        draw = ImageDraw.Draw(layer)
        for _ in range(count):
            px, py = rng.uniform(0, self.W), rng.uniform(0, self.H)
            a, n = rng.uniform(-0.5, 0.5), rng.uniform(*size) * self.s
            dx, dy = np.cos(a) * n, np.sin(a) * n
            k = 0.22
            draw.polygon([(px - dx, py - dy), (px - dy * k, py + dx * k),
                          (px + dx * 0.8, py + dy * 0.8), (px + dy * k, py - dx * k)], fill=255)
        self.ink[(np.asarray(layer) > 127) & mask] = ink

    def wear(self, amount=1.0):
        """Flat ink never prints perfectly: pin holes in it, and specks beside it."""
        holes = self.noise(1.5) + self.noise(40) * 0.5
        self.ink[(self.ink > 0) & (holes > 2.75 / amount)] = 0

    def save(self, path, colours, quality=82):
        table = np.array([hex_rgb(c) for c in colours], np.uint8)
        image = Image.fromarray(table[self.ink]).resize((self.w, self.h), Image.LANCZOS)
        image.save(path, quality=quality, method=6) if str(path).endswith("webp") else image.save(path)
        return image


def chance(values, seed):
    """Repeatable random number from 0 to 1 for each integer."""
    v = np.sin(values * 12.9898 + seed * 78.233) * 43758.5453
    return (v - np.floor(v)).astype(np.float32)


def hex_rgb(value):
    return [int(value[i : i + 2], 16) for i in (1, 3, 5)]


def spline(points, steps=14):
    """Closed Catmull-Rom curve through the points."""
    p = np.array(points, float)
    n, out = len(p), []
    for i in range(n):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2
                              + (3 * b - a - 3 * c + d) * t**3))
    return [tuple(q) for q in out]
