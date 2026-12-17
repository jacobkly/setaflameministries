"""A lit town on a hill, and one landscape per country with what that country is known for."""

import numpy as np

from engrave import Block
from figures import FIRE, PAPER, ground
from landmarks import dzong, minar, taj, truck


def sunrise(b, sun, radius, reach, horizon, gap=13):
    r = np.hypot(b.x - sun[0], b.y - sun[1])
    b.nicks((r > reach * .75) & (b.y < horizon), 130, (1.6, 4), PAPER)
    b.burst(b.y < horizon, np.clip(1.03 - (r / reach) ** .85, 0, .92), sun, FIRE, gap, 90, radius * 1.12, reach * 1.1)
    b.fill((r < radius + b.noise(9) * 1.2) & (b.y < horizon), FIRE)
    return r


def ridge(b, peaks, sun, gap=11, depth=270, tilt=.62, rough=1.0, ink=PAPER):
    """Mountains: each side that faces the sun is carved, the other stays uncut."""
    xs, ys = zip(*peaks)
    crest = np.interp(b.x[0], xs, ys) + (b.noise(34)[0] * 5 + b.noise(11)[0] * 2) * rough
    mask = b.y > crest[None, :]
    b.fill(mask, 0)
    below = np.maximum(b.y - crest[None, :], 0)
    for (ax, ay), (px, py), (bx, by) in zip(peaks, peaks[1:], peaks[2:]):
        if py >= ay or py >= by:
            continue
        toward = 1 if px < sun[0] else -1
        crook = px - toward * (np.abs(((b.y - py) / 74 + .2) % 1 - .5) * 46 - 12) * np.clip((b.y - py) / 90, 0, 1)
        far_x, far_y = (bx, by) if toward > 0 else (ax, ay)
        edge = far_x + toward * np.maximum(b.y - far_y, 0) * tilt + b.wobble * 5
        face = mask & ((b.x - crook) * toward > 0) & ((edge - b.x) * toward > 0)
        b.cut(face, np.clip(1.05 - below / depth, 0, .86), b.x * .5 * toward - b.y * .86, b.y, gap, 84, ink)
    b.fill(mask & (below < 3.2), ink)
    return mask


def hill(width=1800, height=1200):
    """A town on a hill, with every window lit. It cannot be hidden."""
    b = Block(width, height, seed=131)
    top = (900, 560)
    r = np.hypot(b.x - top[0], b.y - top[1])
    b.nicks(r > 720, 170, (1.6, 4), PAPER)
    b.burst(b.y < 900, np.clip(1.03 - (r / 900) ** .85, 0, .9), top, FIRE, 13, 92, 150, 1050)
    ground(b, [(0, 800), (350, 860), (700, 820), (1100, 850), (1450, 790), (width, 840)], top, 1150, 8.5, .8, .3)
    land = ground(b, [(0, 1040), (300, 985), (560, 820), (740, 690), (900, 650), (1060, 690), (1240, 815), (1500, 975), (width, 1030)], top, 1050, 10.5, 1.15, .75)
    rng = np.random.default_rng(5)
    rows = ((648, 5, 96, 92), (716, 8, 98, 84), (792, 11, 100, 80))
    for base, count, step, tall in rows:
        for i in sorted(range(count), key=lambda i: abs(i - (count - 1) / 2), reverse=True):
            x = 900 + (i - (count - 1) / 2) * step + rng.uniform(-12, 12)
            drop = ((x - 900) / 560) ** 2 * 170
            w, h = step * rng.uniform(.84, 1.12) / 2, tall * rng.uniform(.8, 1.4)
            y = base + drop
            box = b.polygon([(x - w, y + 34), (x - w, y - h), (x + w, y - h), (x + w, y + 34)])
            b.fill(b.polygon([(x - w - 5, y + 34), (x - w - 5, y - h - 5), (x + w + 5, y - h - 5), (x + w + 5, y + 34)]), 0)
            side = -1 if x > 900 else 1
            b.cut(box & ((b.x - x) * side > w * .1), np.full_like(r, .55), b.y, b.x, 9, 60, PAPER)
            b.fill(box & (b.y < y - h + 5), PAPER)
            for k in range(2 if w > 44 else 1):
                wx = x - w * .46 + k * w * .72
                wy = y - h * .62 + (k * 7)
                b.fill(b.polygon([(wx - 13, wy - 4), (wx + 15, wy - 4), (wx + 15, wy + 30), (wx - 13, wy + 30)]), 0)
                b.fill(b.polygon([(wx - 9, wy), (wx + 11, wy), (wx + 11, wy + 26), (wx - 9, wy + 26)]), FIRE)
    path = b.polygon([(884, 846), (905, 880), (850, 935), (960, 1010), (900, 1215), (1060, 1215), (1040, 1005), (910, 938), (945, 884), (910, 846)], True) & land
    b.fill(path, PAPER)
    b.cut(path, np.full_like(r, .22), b.x * .8 - b.y * .5, b.y, 24, 110, 0)
    b.wear()
    return b


def plain(width=1800, height=1200):
    """A painted truck on the road from the mountains, past the Minar-e-Pakistan."""
    b = Block(width, height, seed=137)
    sun = (1180, 560)
    sunrise(b, sun, 92, 900, 720)
    ridge(b, [(0, 560), (150, 500), (330, 600), (520, 520), (720, 640), (880, 600), (1060, 690), (1330, 690), (1500, 590), (1640, 640), (width, 560)], sun, 11, 210, .9)
    land = ground(b, [(0, 730), (500, 705), (900, 722), (1300, 706), (width, 735)], sun, 1250, 9, 1.12, .5)
    road = b.polygon([(1120, 712), (1220, 712), (1330, 790), (1520, 930), (1720, 1210), (300, 1210), (640, 1010), (930, 850)], True) & land
    b.fill(road, 0)
    shine = np.clip(1.1 - np.abs(b.x - 1180 + (b.y - 712) * .5) / (120 + (b.y - 712) * .95), 0, .92)
    b.cut(road, shine, b.y, b.x, 15, 74, FIRE)
    minar(b, 850, 775, 590)
    for i, x in enumerate((215, 290, 372, 448, 540, 618)):
        tall = 300 + (i * 67) % 90
        base = 905 - i * 9
        tree = b.polygon([(x, base - tall), (x + 24, base - tall * .72), (x + 33, base - tall * .38), (x + 20, base - 44), (x, base - 34), (x - 20, base - 44), (x - 33, base - tall * .38),
                          (x - 24, base - tall * .72)], True) | b.polygon([(x - 5, base), (x - 4, base - 50), (x + 4, base - 50), (x + 5, base)])
        b.fill(tree, 0)
        b.cut(b.rim(tree, sun, 22, .1), np.full_like(shine, .7), b.y * .9 + b.x * .5, b.x, 11, 40, PAPER)
    truck(b, 1216, 1146, 440)
    b.wear()
    return b


def palm(b, x, y, tall, lean, light):
    top = (x + lean, y - tall)
    trunk = b.polygon([(x - 13, y), (x - 6 + lean * .35, y - tall * .5), (top[0] - 7, top[1]), (top[0] + 7, top[1]), (x + 9 + lean * .35, y - tall * .5), (x + 15, y)], True)
    b.fill(trunk, 0)
    b.fill(b.rim(trunk, light, 5, .3), PAPER)
    for angle, long in ((-172, .50), (-150, .56), (-122, .46), (-92, .34), (-60, .46), (-30, .56), (-8, .50), (14, .36), (168, .36)):
        a = np.radians(angle)
        n = tall * long
        curve = []
        for t in np.linspace(0, 1, 15):
            curve.append((top[0] + np.cos(a) * n * t, top[1] + np.sin(a) * n * t * .75 + n * .62 * t ** 2.3))
        edge = []
        # Leaflets hang from the spine of every frond.
        for i, (px, py) in enumerate(curve):
            drop = n * .17 * np.sin(np.pi * min(i / 14 * .92 + .10, 1))
            edge += [(px, py + drop * .25), (px + np.cos(a) * 7, py + drop)]
        b.fill(b.polygon([(px, py - 2) for px, py in curve] + edge[::-1]), 0)
        b.fill(b.polygon([(px, py - 2.6) for px, py in curve] + [(px, py + 1.4) for px, py in reversed(curve)]), PAPER)


def coast(width=1800, height=1200):
    """The Taj Mahal across the water, with the sun behind its dome."""
    b = Block(width, height, seed=139)
    sun = (760, 400)
    r = sunrise(b, sun, 172, 1000, 735)
    trees, crest = b.below([(0, 690), (200, 660), (420, 700), (640, 682), (900, 705), (1200, 676), (1500, 700), (width, 668)])
    b.fill(trees & (b.y < 760), 0)
    b.cut(trees & (b.y < 752), np.clip(.8 - r / 1500, 0, .6), b.x * .7 + b.y * .7, b.y, 12, 34, PAPER)
    water = b.y >= 742
    b.fill(water, 0)
    shine = np.clip(1.12 - np.abs(b.x - sun[0]) / (110 + (b.y - 742) * .75), 0, .92)
    b.cut(water, shine, b.y, b.x, 13, 92, FIRE)
    b.cut(water & (shine < .1), np.clip(.62 - np.abs(b.x - sun[0]) / 2400, 0, .6), b.y, b.x, 17, 130, PAPER)
    hall = taj(b, 760, 744, 400)
    # The water holds it upside down, broken up by the ripples.
    rows = np.clip(744 * b.s - (np.arange(b.H) - 744 * b.s) * 1.25, 0, b.H - 1).astype(int)
    mirror = hall[rows] & (b.y > 756)
    b.fill(mirror, 0)
    b.cut(mirror, np.clip(1 - (b.y - 750) / 420, .2, .8), b.y, b.x, 13, 92, PAPER)
    rng = np.random.default_rng(9)
    for _ in range(330):
        x, y = rng.uniform(0, width), rng.uniform(1040, 1200)
        n = 10 + (y - 800) * .075
        for lean in (-.5, 0, .5):
            b.fill(b.polygon([(x - 2, y), (x + lean * n, y - n), (x + 2.6, y)]), PAPER if abs(x - sun[0]) > 260 else 0)
    palm(b, 1480, 812, 520, -70, sun)
    palm(b, 1625, 840, 640, 60, sun)
    palm(b, 1350, 800, 380, 46, sun)
    palm(b, 170, 815, 430, 60, sun)
    b.wear()
    return b


def terraces(width=1800, height=1200):
    """High snow peaks over terraced hills."""
    b = Block(width, height, seed=149)
    sun = (560, 480)
    sunrise(b, sun, 84, 900, 760)
    ridge(b, [(0, 560), (110, 470), (240, 590), (420, 640), (620, 600), (760, 430), (850, 500), (1060, 190), (1170, 330), (1250, 270), (1420, 500), (1560, 390), (width, 590)], sun, 12, 420, .7)
    for pts, gap, reach in (([(0, 700), (350, 760), (800, 690), (1200, 760), (width, 660)], 16, 1150),
                            ([(0, 800), (420, 900), (900, 850), (1350, 930), (width, 790)], 22, 1150),
                            ([(0, 1000), (500, 1040), (1000, 1090), (1500, 1040), (width, 960)], 28, 1250)):
        mask, line = b.below(pts)
        b.fill(mask, 0)
        depth = np.maximum(b.y - line[None, :], 0)
        r = np.hypot(b.x - sun[0], b.y - sun[1])
        # Each terrace is a lit step with a dark wall under it.
        step = depth + np.sin(b.x / 170 + pts[0][1]) * 9
        where = (step / (gap * 3.2)) % 1
        tone = np.clip(1.15 - r / reach * .8, .12, .72) * (where < .62)
        b.cut(mask, tone, step, b.x, gap * .52, 150, PAPER, .2)
        b.fill(mask & (np.abs(where - .62) < .05), PAPER)
        b.fill(mask & (depth < 4), PAPER)
    for x, y in ((1290, 968), (1370, 962), (330, 905)):
        b.fill(b.polygon([(x - 44, y + 30), (x - 44, y - 8), (x, y - 40), (x + 44, y - 8), (x + 44, y + 30)]), 0)
        b.fill(b.polygon([(x - 52, y - 4), (x, y - 48), (x + 52, y - 4), (x + 44, y + 2), (x, y - 36), (x - 44, y + 2)]), PAPER)
        b.fill(b.polygon([(x - 9, y + 2), (x + 11, y + 2), (x + 11, y + 22), (x - 9, y + 22)]), FIRE)
    b.wear()
    return b


def forest(width=1800, height=1200):
    """A dzong above a wooded valley, with mist between the slopes."""
    b = Block(width, height, seed=151)
    sun = (1010, 400)
    sunrise(b, sun, 172, 940, 800)
    ridge(b, [(0, 330), (170, 250), (420, 430), (600, 380), (860, 590), (1010, 640), (1180, 590), (1400, 350), (1520, 420), (1690, 240), (width, 330)], sun, 12, 330, .8)
    rng = np.random.default_rng(17)
    for layer, (pts, size) in enumerate((([(0, 560), (420, 640), (900, 790), (1350, 660), (width, 560)], 76), ([(0, 760), (520, 850), (950, 930), (1300, 850), (width, 740)], 118),
                                         ([(0, 980), (500, 1060), (950, 1110), (1400, 1050), (width, 950)], 190))):
        if layer == 1:
            dzong(b, 1010, 830, 560)
        mask, line = b.below(pts)
        # Mist lies behind each wooded slope.
        mist = (b.y > line[None, :] - size * 1.5) & ~mask
        depth = line[None, :] - b.y
        b.cut(mist & (b.ink != FIRE), np.clip(.95 - np.abs(depth - size * .6) / (size * .9), 0, .8), b.y + np.sin(b.x / 210 + layer) * 14, b.x, 13, 190, PAPER)
        b.fill(mask, 0)
        xs = np.arange(-size * .2, width + size, size * .36)
        for x in xs:
            x += rng.uniform(-.1, .1) * size
            if layer == 0 and abs(x - 1010) < 300:
                continue
            base = np.interp(x, b.x[0], line) + size * .24
            n = size * rng.uniform(.8, 1.35)
            side = []
            for t in np.linspace(0, 1, 6):
                side += [(n * (.03 + .23 * t), -n + n * .98 * t), (n * (.015 + .13 * t), -n + n * .98 * t + n * .02)]
            tree = b.polygon([(x + px, base + py) for px, py in side] + [(x - px, base + py) for px, py in reversed(side)])
            b.fill(tree, 0)
            b.fill(b.rim(tree, sun, 2.4 + size * .022, .25), PAPER if layer else FIRE)
    b.wear()
    return b
