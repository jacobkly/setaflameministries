"""Simulates a real fire for direction A and films it. Run: python scripts/art/fire.py

A small fluid solver (buoyancy, vorticity, pressure) burns fuel along the bottom
edge. Heat becomes light the way hot soot does it. Three fires at different
distances go through one virtual lens, and the film blooms red around highlights.
"""

import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.fft import dctn, idctn
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from scipy.signal import fftconvolve

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/assets/lab"
TOKENS = (ROOT / "src/styles/lab/a.tokens.css").read_text(encoding="utf-8")
POSTER = 60
W, H, BED = 400, 285, 34  # BED rows of fuel sit below the picture
VIEW = slice(H - BED - 225, H - BED)
FPS, SECONDS, FADE, WARM = 24, 9, 48, 150
DRAUGHT = 2.6
rng = np.random.default_rng(4)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
KX, KY = np.meshgrid(np.arange(W), np.arange(H))
LAPLACE = 2 * np.cos(np.pi * KX / W) + 2 * np.cos(np.pi * KY / H) - 4
LAPLACE[0, 0] = 1


def advect(field, u, v, dt):
    return map_coordinates(field, (Y - v * dt, X - u * dt), order=1, mode="constant", cval=0)


def drift(frame, size, speed, seed):
    """Slow noise along the fuel bed."""
    local = np.random.default_rng(seed)
    grid = local.normal(0, 1, (40, int(W / size) + 4)).astype(np.float32)
    t = frame * speed
    return map_coordinates(grid, (np.full(W, 2 + t % 34), np.arange(W) / size + 1), order=3)


def simulate():
    u, v, heat, fuel = (np.zeros((H, W), np.float32) for _ in range(4))
    frames = []
    for frame in range(WARM + FPS * SECONDS + FADE):
        for step in range(3):
            dt = 1 / 3
            bed = np.clip(.50 + .46 * drift(frame, 58, .05, 1) + .34 * drift(frame, 15, .16, 2) + .24 * drift(frame, 5, .34, 3), 0, 1.7)
            bed *= np.clip(1.15 - np.abs(np.arange(W) / W - .70) * 3.1, 0, 1)
            fuel[-5:] = np.maximum(fuel[-5:], bed)
            heat[-5:] = np.maximum(heat[-5:], bed * .8)
            burn = fuel * .075 * dt * 3
            fuel = fuel - burn
            heat = heat + burn * .75
            heat -= (.0085 + .016 * heat**2.4) * dt * 1.5
            heat = np.clip(heat, 0, 2)
            v -= np.minimum(heat, 1.1) * .92 * dt
            curl = np.gradient(v, axis=1) - np.gradient(u, axis=0)
            gy, gx = np.gradient(np.abs(curl))
            size = np.hypot(gx, gy) + 1e-5
            u += .42 * (gy / size) * curl * dt
            v -= .42 * (gx / size) * curl * dt
            u += .012 * dt
            # Burning gas swells, which is what pushes the tongues apart.
            div = np.gradient(u, axis=1) + np.gradient(v, axis=0) - burn * 1.9
            p = idctn(dctn(div, type=2) / LAPLACE, type=2)
            gy, gx = np.gradient(p)
            u, v = (u - gx) * .996, (v - gy) * .996
            # A steady draught pulls everything up, so tongues stretch instead of curling over.
            rise = v - DRAUGHT
            u, v = advect(u, u, rise, dt), advect(v, u, rise, dt)
            heat, fuel = advect(heat, u, rise, dt), advect(fuel, u, rise, dt)
        if frame >= WARM:
            frames.append(heat[VIEW].astype(np.float16).copy())
    return np.array(frames)


def aperture(radius, blades=7):
    """The shape of an open lens, a little brighter toward its rim."""
    n = int(np.ceil(radius)) + 1
    y, x = np.mgrid[-n : n + 1, -n : n + 1].astype(np.float32)
    a, r = np.arctan2(y, x), np.hypot(x, y)
    edge = radius * np.cos(np.pi / blades) / np.cos((a + .3) % (2 * np.pi / blades) - np.pi / blades)
    k = np.clip(edge - r + .5, 0, 1) * (.72 + .5 * (r / radius) ** 3)
    return k / k.sum()


def light(heat):
    """Soot glow. Red arrives first, then orange, and only the core goes pale."""
    t = np.clip(heat.astype(np.float32), 0, 1.7)
    e = np.clip(t - .10, 0, None)
    return np.stack([7.0 * e**2.05, 1.55 * e**3.1, .26 * e**5.0], -1)


def film(x):
    """Hable's filmic curve: soft shoulder, real blacks."""
    f = lambda c: (c * (.15 * c + .05) + .004) / (c * (.15 * c + .5) + .06) - .0667
    return np.clip(f(x * 1.2) / f(11.2), 0, 1) ** (1 / 2.2)


BACKGROUND = np.array([int(re.search(r"--bg: #(\w{6});", TOKENS).group(1)[i : i + 2], 16) / 255 for i in (0, 2, 4)])
# Three fires at three distances: time offset, zoom, left edge, lens blur, how hot it looks.
DEPTHS = [(71, 1.1, .0, 4.6, .66), (0, 1.22, .07, 1.2, .86), (128, 2.5, .37, 14.0, .64)]


def glow(frames, i, focus, zoomed, left, size, hot):
    """Light from one fire, cropped by the lens, with the loop already closed."""
    count = len(frames) - FADE
    i %= count
    heat = frames[i + FADE]
    h, w = frames.shape[1:]
    tall, wide = h / zoomed / 1.22, w / zoomed
    x0 = np.clip(left * w, 0, w - wide)
    ys = (h - tall + (np.arange(size[1]) + .5) * tall / size[1] - .5)[:, None]
    xs = (x0 + (np.arange(size[0]) + .5) * wide / size[0] - .5)[None, :]
    look = lambda f: light(hot * map_coordinates(f.astype(np.float32), np.broadcast_arrays(ys, xs), order=3, mode="nearest"))
    raw = look(heat)
    if i >= count - FADE:
        # The end dissolves into what came just before the start.
        t = (i - (count - FADE) + 1) / (FADE + 1)
        t = t * t * (3 - 2 * t)
        raw = raw * (1 - t) + look(frames[i - (count - FADE)]) * t
    k = aperture(focus * size[0] / 640)
    pad = k.shape[0] // 2
    raw = np.pad(raw, ((0, pad), (pad, pad), (0, 0)), mode="edge")
    return np.stack([np.clip(fftconvolve(raw[..., c], k, mode="same"), 0, None) for c in range(3)], -1)[: size[1], pad:-pad]


def develop(frames, i, size, depths=DEPTHS):
    raw = sum(glow(frames, i + offset, focus, zoomed, left, size, hot) for offset, zoomed, left, focus, hot in depths)
    s = size[0] / 400
    bright = np.clip(raw - .9, 0, None)
    halo = np.stack([gaussian_filter(bright[..., 0], 9 * s) * .28, gaussian_filter(bright[..., 1], 5 * s) * .10, gaussian_filter(bright[..., 2], 4 * s) * .05], -1)
    return BACKGROUND + film(raw + halo) * (1 - BACKGROUND)


def encode(frames, name, size, crf, depths=DEPTHS):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-preset", "veryslow", "-crf", str(crf), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", "-map_metadata", "-1", str(OUT / f"{name}.mp4")]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(len(frames) - FADE):
        picture = develop(frames, i, size, depths)
        if i == POSTER:
            Image.fromarray((np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / f"{name}-still.webp", quality=84, method=6)
        pipe.stdin.write((np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    pipe.stdin.close()
    pipe.wait()


if __name__ == "__main__":
    cache = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    if cache and cache.exists():
        frames = np.load(cache)["frames"]
    else:
        frames = simulate()
        if cache:
            np.savez(cache, frames=frames)
    if sys.argv[1:2] == ["test"]:
        shots = [develop(frames, i, (960, 540)) for i in (10, 60, 110, 190)]
        sheet = np.concatenate([np.concatenate(shots[:2], 1), np.concatenate(shots[2:], 1)], 0)
        Image.fromarray((np.clip(sheet, 0, 1) * 255).astype(np.uint8)).save(sys.argv[3])
    else:
        encode(frames, "a-fire", (1280, 720), 26)
        # Two stills taken closer in, for the sections below the hero.
        for name, i, size, depths in (("a-spark", 168, (1200, 1500), [(0, 3.0, .50, 3.0, .86), (64, 2.2, .42, 16.0, .6)]),
                                      ("a-ember", 24, (2000, 900), [(0, 2.1, .30, 2.2, .80), (90, 3.2, .52, 20.0, .62)])):
            still = develop(frames, i, size, depths)
            Image.fromarray((np.clip(still, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / f"{name}.webp", quality=84, method=6)
