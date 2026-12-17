"""Light close up: one flame, and the rooms it fills."""

import numpy as np

from engrave import Block
from figures import FIRE, PAPER, distance, glow, ground, lamp


def flame(size=1500):
    """One flame with its tongues, carved in bands that follow its edge."""
    b = Block(size, size, seed=23)
    at = lambda pts, k=1, ox=0, oy=0: [(size * (.5 + (px - .5) * k + ox), size * (.94 + (py - .94) * k + oy)) for px, py in pts]
    outline = [(.50, .945), (.385, .925), (.285, .855), (.232, .74), (.235, .62), (.285, .535), (.295, .46), (.262, .385),
               (.335, .435), (.372, .515), (.385, .575), (.425, .50), (.425, .40), (.395, .30), (.405, .19), (.475, .055),
               (.468, .165), (.505, .255), (.575, .345), (.612, .435), (.612, .515), (.655, .475), (.672, .405), (.655, .33),
               (.735, .42), (.772, .53), (.765, .62), (.785, .70), (.755, .80), (.69, .88), (.61, .93)]
    body = b.polygon(at(outline), True)
    for px, py, n in ((.30, .335, .030), (.604, .25, .038), (.556, .115, .024), (.722, .285, .022), (.345, .165, .017), (.655, .145, .013)):
        b.fill(b.polygon(at([(px - n*.1, py - n), (px + n*.30, py - n*.1), (px + n*.16, py + n*.8), (px - n*.22, py + n*.25)]), True), FIRE)
    inner = [(.515, .93), (.43, .915), (.375, .86), (.36, .785), (.385, .705), (.43, .63), (.455, .555), (.45, .47), (.51, .56), (.535, .65),
             (.532, .715), (.565, .685), (.585, .63), (.625, .72), (.635, .80), (.605, .875), (.565, .915)]
    heart = b.polygon(at(inner), True)
    core = b.polygon(at([(.51, .915), (.455, .89), (.44, .83), (.468, .765), (.492, .69), (.525, .765), (.558, .83), (.552, .885)]), True)
    depth = distance(b, body)
    b.cut(body, np.clip(1.08 - depth / (size * .17), .3, .93), depth, b.y + b.x * .12, 15, 170, FIRE, .25)
    b.fill(heart, 0)
    inside = distance(b, heart)
    b.cut(heart & (inside > 5), np.clip(.5 + inside / (size * .07), 0, .93), inside - 5, b.y - b.x * .1, 15, 150, PAPER, .25)
    b.fill(core, PAPER)
    b.wear()
    return b


def letter(width=1800, height=1200):
    """A letter, held shut with a seal that burns."""
    b = Block(width, height, seed=157)
    seal = (900, 640)
    r = np.hypot(b.x - seal[0], b.y - seal[1])
    b.burst(np.ones_like(r, bool), np.clip(1.04 - (r / 980) ** .9, 0, .9), seal, FIRE, 13, 92, 300, 1200)
    tilt = np.radians(-5)
    u = (b.x - seal[0]) * np.cos(tilt) + (b.y - seal[1]) * np.sin(tilt)
    v = -(b.x - seal[0]) * np.sin(tilt) + (b.y - seal[1]) * np.cos(tilt)
    u, v = u + b.wobble * 2, v + b.wobble * 2
    half, up, down = 470, 250, 330
    sheet = (np.abs(u) < half) & (v > -up) & (v < down)
    b.fill((np.abs(u) < half + 16) & (v > -up - 16) & (v < down + 16), 0)
    b.fill(sheet, PAPER)
    # The folds: two sides, the bottom, and the flap on top.
    fold = lambda y0, slope: y0 + np.abs(u) * slope
    flap = v < fold(26, -.587)
    lower = v > fold(-20, .745)
    b.cut(sheet & flap, np.clip(.22 + (v + up) / 900, 0, .5), v * .8 + np.abs(u) * .47, u, 15, 130, 0)
    b.cut(sheet & ~flap & ~lower, np.clip(.62 - np.abs(u) / 1300, 0, .6), np.abs(u), v, 14, 110, 0)
    b.cut(sheet & lower, np.full_like(r, .16), v, u, 19, 150, 0)
    for edge in (np.abs(v - fold(26, -.587)), np.where(flap, 99, np.abs(v - fold(-20, .745)))):
        b.fill(sheet & (edge < 6), 0)
    wax = 104 + b.noise(46) * 5 + b.noise(150) * 4
    b.fill(r < wax + 9, 0)
    b.fill(r < wax, FIRE)
    b.fill((np.abs(r - 80) < 3.4), 0)
    tongue = [(0, -1), (.22, -.52), (.5, -.12), (.46, .42), (.2, .66), (-.2, .66), (-.47, .4), (-.44, -.02), (-.24, -.28), (-.12, -.1), (-.06, -.6)]
    b.fill(b.polygon([(seal[0] + x * 62, seal[1] + 8 + y * 62) for x, y in tongue], True), 0)
    b.fill(b.polygon([(seal[0] + x * 25, seal[1] + 26 + y * 28) for x, y in tongue], True), PAPER)
    b.wear()
    return b


def lone_lamp(width=1800, height=1200):
    """A lamp left burning in the middle of nowhere."""
    b = Block(width, height, seed=163)
    light, floor = (1180, 800), 880
    r = np.hypot(b.x - light[0], b.y - light[1])
    b.nicks((b.y < floor) & (r > 420), 260, (1.6, 4.2), PAPER)
    glow(b, b.y < floor, light, 50, 400, 10)
    ground(b, [(0, floor + 26), (500, floor + 6), (1180, floor), (width, floor + 18)], (light[0], floor), 620, 10, 1.15, .6)
    lamp(b, light[0], light[1] + 16, 52)
    b.wear()
    return b
