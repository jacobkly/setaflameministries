"""Renders one candle flame for direction C. Run: python scripts/art/candle.py

The flame is a thin glowing shell of hot soot with a blue root and a dark zone
at the wick. The same flame is then put further and further out of focus, so the
page can build a deep field of candles from four small pictures.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve

from fire import aperture, film

OUT = Path(__file__).resolve().parents[2] / "src/assets/lab"


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def flame(size, centre, base, height, lean=0.0):
    """Light given off by one flame, before any lens."""
    h, w = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (base - y) / height
    c = np.clip(u, 0, 1)
    middle = centre + height * (lean * c**2 + .006 * np.sin(c * 5.2))
    half = height * .335 * np.clip(c + .012, 0, 1) ** .52 * (1 - c) ** .92 * (1 - .34 * smooth(.35, .95, c)) + 1e-3
    d = np.abs(x - middle) / half
    inside = (u > 0) & (u < 1)
    chord = np.sqrt(np.clip(1 - d**2, 0, 1)) * inside
    # Soot only glows once it has climbed clear of the wick, and burns out at the tip.
    soot = smooth(.10, .40, c) * (1 - .55 * smooth(.72, 1.0, c))
    dark = np.exp(-(((x - middle) / (height * .052)) ** 2 + ((u - .13) / .115) ** 2))
    body = chord**.8 * soot * (1 - .72 * dark)
    core = chord**2.4 * smooth(.24, .52, c) * (1 - smooth(.62, .96, c) * .6)
    rim = np.clip(chord, 0, 1) ** .5 * soot
    root = np.exp(-((d - .90) / .16) ** 2) * inside * np.exp(-((c - .045) / .085) ** 2)
    veil = chord**.6 * np.exp(-((c - .05) / .10) ** 2)
    light = (body[..., None] * np.array([2.6, .84, .10]) + core[..., None] * np.array([3.3, 1.85, .55])
             + rim[..., None] * np.array([.80, .15, .008]) + root[..., None] * np.array([.04, .10, .40]) + veil[..., None] * np.array([.03, .03, .08]))
    return np.stack([gaussian_filter(light[..., i], height * s) for i, s in enumerate((.010, .0085, .0075))], -1)


def wick(size, centre, base, height):
    h, w = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = (base - y) / height
    bend = centre + height * np.where(v > .06, (v - .06) ** 2 * 1.9, 0)
    solid = gaussian_filter(((np.abs(x - bend) < height * .0125) & (v > -.075) & (v < .185)).astype(np.float32), height * .0035)
    tip = np.exp(-(((x - bend) / (height * .014)) ** 2 + ((v - .165) / .026) ** 2))
    return solid, tip


def taper(size, centre, base, height, rng):
    """The top of a thin wax candle, lit from inside by its own flame."""
    h, w = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = (y - base) / height
    edge = height * .30 + gaussian_filter(rng.normal(0, 1, h), height * .05)[:, None] * height * .030
    d = np.abs(x - centre) / edge
    lip = .055 + .030 * np.cos(np.clip(d, 0, 1) * np.pi) + .012 * np.sin((x - centre) / height * 21)
    solid = ((d < 1) & (v > lip)).astype(np.float32)
    depth = np.clip(v - lip, 0, None)
    grain = gaussian_filter(rng.normal(0, 1, (h, w)), (height * .09, height * .016))
    grain /= grain.std()
    glow = np.exp(-depth / .20) * (1 - .42 * np.clip(d, 0, 1) ** 2) * (1 + .07 * grain)
    skin = np.exp(-depth / .95) * (1 - d**2 * .55).clip(0, 1) * .06
    light = solid[..., None] * (glow[..., None] * np.array([.62, .16, .028]) + skin[..., None] * np.array([.55, .20, .07]))
    pool = np.exp(-(depth / .016) ** 2) * solid * (d < .93)
    light += pool[..., None] * np.array([1.3, .50, .13]) * .8
    soft = height * .005
    return np.stack([gaussian_filter(light[..., i], soft) for i in range(3)], -1), gaussian_filter(solid, soft)


def bloom(light, height):
    bright = np.clip(light - .75, 0, None)
    air = np.array([.50, .20, .06])
    return light + np.stack([gaussian_filter(bright[..., i], height * s) * k for i, (s, k) in enumerate(((.075, .10), (.05, .05), (.03, .03)))], -1) \
        + gaussian_filter(bright.mean(-1), height * .42)[..., None] * air * .22


def save(picture, name):
    Image.fromarray((np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / name, quality=88, method=6)


if __name__ == "__main__":
    rng = np.random.default_rng(2)
    # The hero candle, flame and wax as two layers so the page can move the flame alone.
    size, centre, base, height = (1500, 1000), 500, 900, 560
    fire = flame(size, centre, base, height)
    solid, tip = wick(size, centre, base, height)
    wax, _ = taper(size, centre, base, height, rng)
    body = wax * (1 - solid[..., None]) + tip[..., None] * np.array([2.2, .42, .05])
    # Both layers reach pure black before their edges, so no frame shows on the page.
    y, x = np.mgrid[0 : size[0], 0 : size[1]].astype(np.float32)
    far = np.hypot(x - centre, (y - base + height / 2) * .8)
    grain = rng.uniform(-.5, .5, (*size, 1)) / 255 * 1.6
    halo = (1 - smooth(230, 490, far))[..., None]
    fall = (1 - smooth(base + 120, size[0] - 20, y))[..., None]
    save((film(bloom(fire * (1 - .80 * solid[..., None]), height)) + grain) * halo, "c-flame.webp")
    save(film(body) * fall, "c-wax.webp")
    if sys.argv[1:] == ["test"]:
        save(film(bloom(fire * (1 - .8 * solid[..., None]) + body, height)), "../../../docs/candle.webp")
    # The field: the same flame at four focus depths, side by side.
    cell = 256
    cells = []
    for blur, tall in ((0, 170), (6, 150), (17, 110), (44, 46)):
        light = flame((cell, cell), cell / 2, cell / 2 + tall * .52, tall)
        if blur:
            k = aperture(blur)
            light = np.stack([np.clip(fftconvolve(light[..., i], k, mode="same"), 0, None) for i in range(3)], -1)
        fade = np.clip((cell / 2 - np.hypot(*(np.mgrid[0:cell, 0:cell] - cell / 2 + .5))) / 14, 0, 1)
        cells.append(film(light * (1.1 if tall > 60 else 5)) * fade[..., None])
    save(np.concatenate(cells, 1), "c-field.webp")
